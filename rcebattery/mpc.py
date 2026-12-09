"""Causal controllers: C2 (price rule) and C3 (model-predictive control on forecasts). PLAN.md, "Controllers".

Information available at a decision taken at time t (PLAN.md, "Information timing"):
- RCE of the current day; RCE of the next day from 15:00 local time, before that a persistence forecast (the current
  day's prices at the same clock time);
- PV: archived Open-Meteo forecasts of plane-of-array irradiance and air temperature (Previous Runs API), each value
  tagged with its lead time of 1, 2 or 3 days. For every hour of the horizon C3 takes the shortest lead whose run
  was out by t (issue time = valid time - lead, plus ``AVAILABILITY_H`` for the run to be published), and scales it
  by the ratio of observed to forecast PV over the previous ``BIAS_DAYS`` days (observations known up to the day
  before). The same PV model as for observed weather turns irradiance into kWh per kWp;
- load: for each household, the mean of the previous seven days at the same local quarter-hour;
- the marginal deposit value by calendar month, taken from C1's ledger (what the household learns from its bills).

C3 re-plans every ``replan_steps`` quarter-hours (one hour by default) with the LP of ``controllers`` over the
horizon to the end of the next day, then runs the plan on the device in modes: it charges from actual PV surplus
when the plan charges, when it is behind the planned SoC, or when RCE is not positive; it covers the house's actual
deficit unless the plan deliberately holds energy, keeping a reserve for the exports planned later in the horizon;
and it exports from the battery where the plan does.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from . import STEP_HOURS
from .controllers import FLOW_COLUMNS, Battery, Site, _check_inputs, _lp_window
from .data import hold_steps, pv_from_weather

TZ = "Europe/Warsaw"
LEADS = (1, 2, 3)
AVAILABILITY_H = 6.0
BIAS_DAYS = 30
PV_LOAD, PV_CH, PV_EXP, CURT, DIS_LOAD, DIS_EXP, IMP, GRID_CH, SOC = range(len(FLOW_COLUMNS))


def previous_runs(path: Path) -> pd.DataFrame:
    """Open-Meteo Previous Runs JSON -> hourly frame indexed by hour start (UTC), columns gti_N and t_N."""
    h = json.loads(Path(path).read_text())["hourly"]
    idx = pd.DatetimeIndex(pd.to_datetime(h["time"])).tz_localize("UTC") - pd.Timedelta(hours=1)
    cols = {}
    for n in LEADS:
        cols[f"gti_{n}"] = h[f"global_tilted_irradiance_previous_day{n}"]
        cols[f"t_{n}"] = h[f"temperature_2m_previous_day{n}"]
    return pd.DataFrame(cols, index=idx).astype(float)


def _local_days(index: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Day number (0 = first local day), quarter-hour slot of the local clock (0-95) and local hour per step."""
    local = index.tz_convert(TZ)
    dates = pd.DatetimeIndex(local.date)
    day = ((dates - dates[0]).days).to_numpy()
    slot = ((local.hour * 60 + local.minute) // 15).to_numpy()
    return day, slot, local.hour.to_numpy()


def _day_matrix(values: np.ndarray, day: np.ndarray, slot: np.ndarray) -> np.ndarray:
    """Days x 96 matrix of the mean value per local quarter-hour (NaN where a day has no such slot)."""
    total = np.zeros((day.max() + 1, 96))
    count = np.zeros_like(total)
    np.add.at(total, (day, slot), values)
    np.add.at(count, (day, slot), 1.0)
    with np.errstate(invalid="ignore"):
        return total / np.where(count > 0, count, np.nan)


@dataclass
class PvForecaster:
    """Causal PV forecast in kWh per kWp per step on a fixed step index."""

    index: pd.DatetimeIndex
    raw: np.ndarray  # leads x steps, without bias correction
    bias: np.ndarray  # leads x days, factor known at the start of each local day
    valid_end_h: np.ndarray  # hour (since epoch) at which each step's forecast hour ends
    day: np.ndarray

    @classmethod
    def build(cls, prev: pd.DataFrame, observed_kwh_per_kwp: pd.Series, index: pd.DatetimeIndex,
              scale: float) -> PvForecaster:
        day, _, _ = _local_days(index)
        raw = np.vstack([hold_steps(pv_from_weather(pd.DataFrame({"poa_w_m2": prev[f"gti_{n}"],
                                                                   "t_air_c": prev[f"t_{n}"]}), scale=scale), index)
                         .to_numpy() for n in LEADS])
        obs = observed_kwh_per_kwp.reindex(index).fillna(0.0).to_numpy()
        days = day.max() + 1
        obs_day = np.bincount(day, weights=obs, minlength=days)
        bias = np.ones((len(LEADS), days))
        for i in range(len(LEADS)):
            fc_day = np.bincount(day, weights=raw[i], minlength=days)
            for d in range(days):
                lo = max(0, d - BIAS_DAYS)
                f, o = fc_day[lo:d].sum(), obs_day[lo:d].sum()  # days before d only
                if d - lo >= 7 and f > 0:
                    bias[i, d] = float(np.clip(o / f, 0.5, 2.0))
        hour_start = index.tz_convert("UTC").floor("h")
        valid_end_h = (hour_start.as_unit("ns").asi8 // 3_600_000_000_000 + 1).astype(float)
        return cls(index=index, raw=raw, bias=bias, valid_end_h=valid_end_h, day=day)

    def forecast(self, t: int, steps: np.ndarray) -> np.ndarray:
        """Forecast for ``steps`` (positions) as known at the start of step ``t``."""
        now_h = self.index[t].value / 3_600_000_000_000
        lead = np.ceil((self.valid_end_h[steps] - now_h + AVAILABILITY_H) / 24.0).astype(int)
        lead = np.clip(lead, LEADS[0], LEADS[-1])
        rows = lead - LEADS[0]
        return self.raw[rows, steps] * self.bias[rows, self.day[t]]


def load_profiles(load: np.ndarray, day: np.ndarray, slot: np.ndarray, days_back: int = 7) -> np.ndarray:
    """Days x 96: for each day, the mean load of the previous ``days_back`` days per local quarter-hour."""
    m = _day_matrix(load, day, slot)
    out = np.full_like(m, np.nan)
    for d in range(m.shape[0]):
        lo = max(0, d - days_back)
        if d > lo:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                out[d] = np.nanmean(m[lo:d], axis=0)
    fallback = np.nanmean(m[: days_back + 1], axis=0)  # first days only: warm-up, not scored
    return np.where(np.isnan(out), fallback, out)


def c2_rule(df: pd.DataFrame, battery: Battery, site: Site, device, export_value: np.ndarray, threshold: float,
            hours: tuple[int, int] = (16, 22)) -> pd.DataFrame:
    """C2: C1 on the device, plus discharge to the grid between ``hours`` whenever the export value of the
    quarter-hour (lambda_m x 1.23 x max(RCE, 0)) reaches ``threshold``."""
    _check_inputs(df)
    pv, load = df["pv_kwh"].to_numpy(float), df["load_kwh"].to_numpy(float)
    _, _, hour = _local_days(df.index)
    n = len(df)
    out = np.zeros((n, len(FLOW_COLUMNS) + 1))
    p_step, cap_step = battery.power_kw * STEP_HOURS, site.export_cap_kw * STEP_HOURS
    standby = device.standby_w / 1000.0 * STEP_HOURS
    e = battery.soc_initial * battery.capacity_kwh
    for t in range(n):
        pv_load = min(pv[t], load[t])
        s, d = pv[t] - pv_load, load[t] - pv_load
        ch = min(s, p_step, max(battery.e_max - e, 0.0) / device.eta_charge)
        e += ch * device.eta_charge
        pv_exp = min(s - ch, cap_step)
        avail = max(e - battery.e_min, 0.0)
        want_exp = 0.0
        if hours[0] <= hour[t] < hours[1] and export_value[t] >= threshold:
            want_exp = max(min(p_step - min(d, p_step), cap_step - pv_exp), 0.0)
        total = device.ac_to_deliver(min(d, p_step) + want_exp, avail)
        dis_load = min(total, d)
        dis_exp = total - dis_load
        e -= device.discharge_dc_kwh(total)
        idle = ch <= 1e-12 and total <= 1e-12
        out[t] = [pv_load, ch, pv_exp, s - ch - pv_exp, dis_load, dis_exp, d - dis_load, 0.0, e,
                  standby if idle else 0.0]
    return pd.DataFrame(out, index=df.index, columns=[*FLOW_COLUMNS, "standby"])


NOWCAST_STEPS = 8  # two hours of measured PV
NOWCAST_FADE_STEPS = 16  # the correction fades out over four hours


def c3_mpc(df: pd.DataFrame, battery: Battery, site: Site, device, import_price: np.ndarray,
           lambda_by_month: pd.Series, wear_cost_per_kwh: float, pv_forecast: PvForecaster, kwp: float,
           replan_steps: int = 4, correction_factor: float = 1.23, terminal_value: float = 0.0,
           export_floor: float | None = None, nowcast: bool = False) -> pd.DataFrame:
    """C3: re-plan every ``replan_steps`` with forecasts, run each plan on the device in modes (module docstring).

    Options (all off reproduces the registered C3): ``terminal_value`` credits energy left at the end of the horizon
    (PLN per kWh); ``export_floor`` allows battery export only in steps whose export value reaches it; ``nowcast``
    scales the next hours of the PV forecast by the ratio of measured to forecast PV over the last two hours
    (clipped to 0.3-2), fading to no correction over four hours."""
    _check_inputs(df)
    pv, load, rce = (df[c].to_numpy(float) for c in ("pv_kwh", "load_kwh", "rce"))
    n = len(df)
    day, slot, hour = _local_days(df.index)
    month = df.index.tz_convert(TZ).month.to_numpy()
    lam = lambda_by_month.reindex(range(1, 13)).fillna(1.0).to_numpy()
    profiles = load_profiles(load, day, slot)
    prices_by_day = _day_matrix(rce, day, slot)
    day_end = np.zeros(day.max() + 1, dtype=int)
    day_end[day] = np.arange(n)
    p_step, cap_step = battery.power_kw * STEP_HOURS, site.export_cap_kw * STEP_HOURS
    standby = device.standby_w / 1000.0 * STEP_HOURS
    out = np.zeros((n, len(FLOW_COLUMNS) + 1))
    e = battery.soc_initial * battery.capacity_kwh
    for t0 in range(0, n, replan_steps):
        d0 = day[t0]
        last_known_day = d0 + 1 if hour[t0] >= 15 else d0
        end = day_end[min(d0 + 1, day.max())] + 1
        steps = np.arange(t0, end)
        pv_f = pv_forecast.forecast(t0, steps) * kwp
        if nowcast and t0 >= NOWCAST_STEPS:
            past = np.arange(t0 - NOWCAST_STEPS, t0)
            expected = float(pv_forecast.forecast(t0, past).sum() * kwp)
            if expected > 0.05 * NOWCAST_STEPS * STEP_HOURS * kwp:  # only in daylight with a meaningful forecast
                ratio = float(np.clip(pv[past].sum() / expected, 0.3, 2.0))
                fade = np.clip(1.0 - np.arange(len(steps)) / NOWCAST_FADE_STEPS, 0.0, 1.0)
                pv_f = pv_f * (1.0 + (ratio - 1.0) * fade)
        load_f = profiles[d0, slot[steps]]
        price = rce[steps].copy()
        unknown = day[steps] > last_known_day
        if unknown.any():
            guess = prices_by_day[d0, slot[steps][unknown]]
            price[unknown] = np.where(np.isnan(guess), np.nanmean(prices_by_day[d0]), guess)
        export_value = lam[month[steps] - 1] * correction_factor * np.maximum(price, 0.0)
        cap_exp = None if export_floor is None else np.where(export_value >= export_floor, np.inf, 0.0)
        plan = _lp_window(pv_f, load_f, import_price[steps], export_value, battery, site,
                          min(max(e, battery.e_min), battery.e_max), wear_cost_per_kwh, terminal_value, cap_exp)
        planned_deficit = load_f - np.minimum(pv_f, load_f)
        for j in range(min(replan_steps, end - t0)):
            t = t0 + j
            p = plan[j]
            pv_load = min(pv[t], load[t])
            s, d = pv[t] - pv_load, load[t] - pv_load
            charge_ok = p[PV_CH] > 1e-6 or rce[t] <= 0.0 or p[SOC] > e + 1e-6
            ch = min(s, p_step, max(battery.e_max - e, 0.0) / device.eta_charge) if charge_ok else 0.0
            e += ch * device.eta_charge
            cover = p[DIS_LOAD] > 1e-6 or planned_deficit[j] <= 1e-6
            reserve = battery.e_min + plan[j + 1:, DIS_EXP].sum() / battery.eta_discharge
            house = device.ac_to_deliver(min(d, p_step), max(e - reserve, 0.0)) if (cover and d > 0) else 0.0
            want_exp = 0.0
            if p[DIS_EXP] > 1e-6:
                want_exp = max(min(p[DIS_EXP], p_step - house, cap_step), 0.0)
            total = device.ac_to_deliver(house + want_exp, max(e - battery.e_min, 0.0))
            dis_load = min(house, total)
            dis_exp = total - dis_load
            e -= device.discharge_dc_kwh(total)
            pv_exp = min(s - ch, max(cap_step - dis_exp, 0.0))
            idle = ch <= 1e-12 and total <= 1e-12
            out[t] = [pv_load, ch, pv_exp, s - ch - pv_exp, dis_load, dis_exp, d - dis_load, 0.0, e,
                      standby if idle else 0.0]
    return pd.DataFrame(out, index=df.index, columns=[*FLOW_COLUMNS, "standby"])
