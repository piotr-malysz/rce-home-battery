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
from scipy import sparse

from . import STEP_HOURS
from .controllers import FLOW_COLUMNS, Battery, Site, _check_inputs, _lp_window, solve_lp
from .data import hold_steps, hour_mean_temperature, pv_from_weather
from .tariffs import hourly_export_price

TZ = "Europe/Warsaw"
LEADS = (1, 2, 3)
AVAILABILITY_H = 7.0  # review of 2026-12-11, Q28: 6-hourly runs out up to 7 h after their start
BIAS_DAYS = 30
QUANTILES = (0.10, 0.25, 0.50, 0.75, 0.90)
PV_LOAD, PV_CH, PV_EXP, CURT, DIS_LOAD, DIS_EXP, IMP, GRID_CH, SOC = range(len(FLOW_COLUMNS))


def previous_runs(path: Path) -> pd.DataFrame:
    """Open-Meteo Previous Runs JSON -> hourly frame indexed by hour start (UTC), columns gti_N and t_N."""
    h = json.loads(Path(path).read_text())["hourly"]
    idx = pd.DatetimeIndex(pd.to_datetime(h["time"])).tz_localize("UTC") - pd.Timedelta(hours=1)
    cols = {}
    for n in LEADS:
        cols[f"gti_{n}"] = h[f"global_tilted_irradiance_previous_day{n}"]
        cols[f"t_{n}"] = h[f"temperature_2m_previous_day{n}"]
    out = pd.DataFrame(cols, index=idx).astype(float)
    return out.assign(**{f"t_{n}": hour_mean_temperature(out[f"t_{n}"]) for n in LEADS})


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
    ratio_q: np.ndarray | None = None  # days x QUANTILES: observed / bias-corrected forecast, previous 30 days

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
        # quantiles of observed / forecast PV (2-day lead, bias-corrected) over daylight steps of the previous 30 days
        ref = raw[1] * bias[1, day]
        light = ref > 0.02  # above 80 W per kWp
        ratio = np.where(light, obs / np.where(light, ref, 1.0), np.nan)
        ratio_q = np.ones((days, len(QUANTILES)))
        for d in range(days):
            sel = (day >= d - BIAS_DAYS) & (day < d) & light
            if sel.sum() >= 200:
                ratio_q[d] = np.quantile(ratio[sel], QUANTILES)
        return cls(index=index, raw=raw, bias=bias, valid_end_h=valid_end_h, day=day, ratio_q=ratio_q)

    def quantile_factor(self, t: int, q: float) -> float:
        """Factor turning the point forecast into its q-quantile, as known at step ``t`` (1 without history)."""
        if self.ratio_q is None:
            return 1.0
        return float(np.interp(q, QUANTILES, self.ratio_q[self.day[t]]))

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


def load_quantile_profiles(load: np.ndarray, day: np.ndarray, slot: np.ndarray, q: float,
                           days_back: int = 14) -> np.ndarray:
    """Days x 96: for each day, the q-quantile of the previous ``days_back`` days per local quarter-hour."""
    m = _day_matrix(load, day, slot)
    out = np.full_like(m, np.nan)
    for d in range(1, m.shape[0]):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            out[d] = np.nanquantile(m[max(0, d - days_back):d], q, axis=0)
    fallback = np.nanquantile(m[: days_back + 1], q, axis=0)  # first days only: warm-up, not scored
    return np.where(np.isnan(out), fallback, out)


def _scenario_plan(pvs, loads, weights, import_price, export_value, battery, site, e0, wear, terminal_value,
                   cap_exp, couple_step, cap_deficit: bool = True):
    """Stochastic LP: one copy of the window per scenario, costs weighted, sharing the SoC at ``couple_step`` (the
    end of the hour about to be executed). Returns scenarios x steps x FLOW_COLUMNS."""
    lps = [_lp_window(pv, ld, import_price, export_value, battery, site, e0, wear, terminal_value, cap_exp,
                      build_only=True, cap_deficit=cap_deficit) for pv, ld in zip(pvs, loads)]
    k = len(FLOW_COLUMNS)
    n_var = lps[0][0].size
    n_sc = len(lps)
    c = np.concatenate([w * lp[0] for w, lp in zip(weights, lps)] + [np.zeros(1)])
    zero = sparse.csr_matrix((lps[0][1].shape[0] * n_sc, 1))
    a_eq = sparse.hstack([sparse.block_diag([lp[1] for lp in lps]), zero])
    cols = [i * n_var + couple_step * k + SOC for i in range(n_sc)]
    coupling = sparse.csr_matrix((np.r_[np.ones(n_sc), -np.ones(n_sc)],
                                  (np.r_[np.arange(n_sc), np.arange(n_sc)], np.r_[cols, [n_var * n_sc] * n_sc])),
                                 shape=(n_sc, n_var * n_sc + 1))
    a_eq = sparse.vstack([a_eq, coupling]).tocsr()
    b_eq = np.concatenate([lp[2] for lp in lps] + [np.zeros(n_sc)])
    a_ub = sparse.hstack([sparse.block_diag([lp[3] for lp in lps]),
                          sparse.csr_matrix((lps[0][3].shape[0] * n_sc, 1))]).tocsr()
    b_ub = np.concatenate([lp[4] for lp in lps])
    lb = np.concatenate([lp[5] for lp in lps] + [[battery.e_min]])
    ub = np.concatenate([lp[6] for lp in lps] + [[battery.e_max]])
    x = solve_lp(c, a_eq, b_eq, a_ub, b_ub, lb, ub)
    return x[: n_var * n_sc].reshape(n_sc, -1, k)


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


class DynamicImport:
    """Import price a dynamic tariff implies for a price guess: distribution + VAT x (price + adder), with the price
    averaged over each clock hour as the tariff bills it (``tariffs.tariff_dynamic``; review of 2026-12-11, Q26).
    ``hour``: an hour number per step of the simulation index. Picklable."""

    def __init__(self, distribution: np.ndarray, adder: float, vat: float = 1.23, hour: np.ndarray | None = None):
        self.distribution, self.adder, self.vat = np.asarray(distribution, dtype=float), adder, vat
        self.hour = None if hour is None else np.asarray(hour)

    def __call__(self, price: np.ndarray, steps: np.ndarray) -> np.ndarray:
        price = np.asarray(price, dtype=float)
        if self.hour is not None:  # mean of the price guess over the steps of each hour within the window
            _, inv = np.unique(self.hour[steps], return_inverse=True)
            price = (np.bincount(inv, weights=price) / np.bincount(inv))[inv]
        return self.distribution[steps] + self.vat * (price + self.adder)


NOWCAST_STEPS = 8  # two hours of measured PV
NOWCAST_FADE_STEPS = 16  # the correction fades out over four hours


def c3_mpc(df: pd.DataFrame, battery: Battery, site: Site, device, import_price: np.ndarray,
           lambda_by_month: pd.Series, wear_cost_per_kwh: float, pv_forecast: PvForecaster, kwp: float,
           replan_steps: int = 4, correction_factor: float = 1.23, terminal_value: float = 0.0,
           export_floor: float | None = None, nowcast: bool = False, pv_quantile: float | None = None,
           load_quantile: float | None = None, scenarios: tuple | None = None,
           import_from_price=None, calendar_lines: list | None = None, charge_free: bool = True,
           reserve_until_charge: bool = True, hourly_export: bool = True, cap_deficit: bool = True) -> pd.DataFrame:
    """C3: re-plan every ``replan_steps`` with forecasts, run each plan on the device in modes (module docstring).

    Tariff options: ``import_from_price`` (e.g. ``DynamicImport``) turns the plan's price guess into the import price
    it plans with, for tariffs that follow the day-ahead price; ``export_floor="import"`` sets the floor of each step
    to its planned import price (before 2026-12-11: plus ``wear_cost_per_kwh``); a site with ``allow_grid_charging`` executes the plan's
    grid charging.

    Options (all off reproduces the registered C3): ``terminal_value`` credits energy left at the end of the horizon
    (PLN per kWh); ``export_floor`` allows battery export only in steps whose export value reaches it; ``nowcast``
    scales the next hours of the PV forecast by the ratio of measured to forecast PV over the last two hours
    (clipped to 0.3-2), fading to no correction over four hours.

    Quantile options (C4): ``pv_quantile`` and ``load_quantile`` plan with those quantiles instead of the point
    forecasts (guard bands); ``scenarios`` = ((weight, pv_q, load_q), ...) plans all scenarios at once sharing the SoC
    at the end of the hour about to be executed, and executes the heaviest scenario's plan for that hour. PV quantiles
    come from the forecaster's error ratios, load quantiles from the previous 14 days per quarter-hour.

    C5 options: ``calendar_lines`` adds the calendar ageing cost of holding energy to the plan
    (``ageing.calendar_cost_lines``); ``charge_free=False`` drops the execution rule that charges from PV whenever
    RCE <= 0, so charging follows the plan (or a SoC behind it).

    Corrections, each True as run since and False as run before (until 2026-12-13 module switches of the same names
    in capitals; ``hourly_export`` was ``HOURLY_EXPORT_PRICE``):
    ``reserve_until_charge`` (second review of 2026-12-12, point 5; second corrections, design 4): the reserve held
    back for planned battery exports counts only the exports before the plan's next charge; False counts every export
    to the end of the horizon, including energy the plan only charges later (the round-1 results of 2026-12-12).
    ``hourly_export`` (second corrections, design 3): under hourly balancing a kWh exported in any quarter of a
    net-export hour is worth the hour's mean of max(RCE, 0), and the plan's export value and the rule "charge from PV
    when export earns nothing" use it; False uses each quarter's own max(RCE, 0) (round 1).
    ``cap_deficit``: the LP hull of ``controllers._lp_window``."""
    _check_inputs(df)
    pv, load, rce = (df[c].to_numpy(float) for c in ("pv_kwh", "load_kwh", "rce"))
    rce_exp = (hourly_export_price(df["rce"]).to_numpy(float) if hourly_export else np.maximum(rce, 0.0))
    n = len(df)
    day, slot, hour = _local_days(df.index)
    month = df.index.tz_convert(TZ).month.to_numpy()
    lam = lambda_by_month.reindex(range(1, 13)).fillna(1.0).to_numpy()
    profiles = load_profiles(load, day, slot)
    needed = set()
    if load_quantile is not None:
        needed.add(load_quantile)
    for _, _, lq in scenarios or ():
        needed.add(lq)
    load_q = {q: load_quantile_profiles(load, day, slot, q) for q in needed}
    main = int(np.argmax([w for w, _, _ in scenarios])) if scenarios else 0
    prices_by_day = _day_matrix(rce, day, slot)
    export_by_day = _day_matrix(rce_exp, day, slot)
    day_end = np.zeros(day.max() + 1, dtype=int)
    day_end[day] = np.arange(n)
    p_step, cap_step = battery.power_kw * STEP_HOURS, site.export_cap_kw * STEP_HOURS
    standby = device.standby_w / 1000.0 * STEP_HOURS
    out = np.zeros((n, len(FLOW_COLUMNS) + 1))
    e = battery.soc_initial * battery.capacity_kwh
    fallbacks = 0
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
        price, price_exp = rce[steps].copy(), rce_exp[steps].copy()
        unknown = day[steps] > last_known_day
        if unknown.any():
            guess = prices_by_day[d0, slot[steps][unknown]]
            price[unknown] = np.where(np.isnan(guess), np.nanmean(prices_by_day[d0]), guess)
            guess = export_by_day[d0, slot[steps][unknown]]
            price_exp[unknown] = np.where(np.isnan(guess), np.nanmean(export_by_day[d0]), guess)
        export_value = lam[month[steps] - 1] * correction_factor * price_exp
        imp_plan = import_price[steps] if import_from_price is None else import_from_price(price, steps)
        if isinstance(export_floor, str):  # "import": the step's import price (review of 2026-12-11, Q6: the wear of
            floor = imp_plan  # discharging is paid whether the kWh goes to the grid now or to the house later)
        else:
            floor = export_floor
        cap_exp = None if floor is None else np.where(export_value >= floor, np.inf, 0.0)
        e_now = min(max(e, battery.e_min), battery.e_max)
        plan = None
        if scenarios:
            pvs = [pv_f * pv_forecast.quantile_factor(t0, pq) for _, pq, _ in scenarios]
            loads = [load_q[lq][d0, slot[steps]] for _, _, lq in scenarios]
            try:
                plans = _scenario_plan(pvs, loads, [w for w, _, _ in scenarios], imp_plan, export_value,
                                       battery, site, e_now, wear_cost_per_kwh, terminal_value, cap_exp,
                                       min(replan_steps, len(steps)) - 1, cap_deficit=cap_deficit)
                plan, pv_f, load_f = plans[main], pvs[main], loads[main]
            except RuntimeError:  # solver failure: plan this hour on the point forecasts, and count it
                fallbacks += 1
        if plan is None:
            if pv_quantile is not None:
                pv_f = pv_f * pv_forecast.quantile_factor(t0, pv_quantile)
            if load_quantile is not None:
                load_f = load_q[load_quantile][d0, slot[steps]]
            plan = _lp_window(pv_f, load_f, imp_plan, export_value, battery, site, e_now,
                              wear_cost_per_kwh, terminal_value, cap_exp, calendar_lines=calendar_lines,
                              cap_deficit=cap_deficit)
        planned_deficit = load_f - np.minimum(pv_f, load_f)
        for j in range(min(replan_steps, end - t0)):
            t = t0 + j
            p = plan[j]
            pv_load = min(pv[t], load[t])
            s, d = pv[t] - pv_load, load[t] - pv_load
            charge_ok = p[PV_CH] > 1e-6 or (charge_free and rce_exp[t] <= 0.0) or p[SOC] > e + 1e-6
            ch = min(s, p_step, max(battery.e_max - e, 0.0) / device.eta_charge) if charge_ok else 0.0
            e += ch * device.eta_charge
            grid_ch = 0.0
            if site.allow_grid_charging and p[GRID_CH] > 1e-6:
                grid_ch = max(min(p[GRID_CH], p_step - ch, max(battery.e_max - e, 0.0) / device.eta_charge), 0.0)
                e += grid_ch * device.eta_charge
            cover = p[DIS_LOAD] > 1e-6 or planned_deficit[j] <= 1e-6
            later = plan[j + 1:]
            if reserve_until_charge:  # only the exports planned before the plan charges again
                charging = np.flatnonzero(later[:, PV_CH] + later[:, GRID_CH] > 1e-6)
                later = later[: charging[0]] if charging.size else later
            reserve = battery.e_min + later[:, DIS_EXP].sum() / battery.eta_discharge
            house = device.ac_to_deliver(min(d, p_step), max(e - reserve, 0.0)) if (cover and d > 0) else 0.0
            want_exp = 0.0
            if p[DIS_EXP] > 1e-6:
                want_exp = max(min(p[DIS_EXP], p_step - house, cap_step), 0.0)
            total = device.ac_to_deliver(house + want_exp, max(e - battery.e_min, 0.0))
            dis_load = min(house, total)
            dis_exp = total - dis_load
            e -= device.discharge_dc_kwh(total)
            pv_exp = min(s - ch, max(cap_step - dis_exp, 0.0))
            idle = ch + grid_ch <= 1e-12 and total <= 1e-12
            out[t] = [pv_load, ch, pv_exp, s - ch - pv_exp, dis_load, dis_exp, d - dis_load, grid_ch, e,
                      standby if idle else 0.0]
    flows = pd.DataFrame(out, index=df.index, columns=[*FLOW_COLUMNS, "standby"])
    flows.attrs["scenario_fallbacks"] = fallbacks
    return flows


def c1_delayed(df: pd.DataFrame, battery: Battery, site: Site, device, pv_forecast: PvForecaster, kwp: float,
               safety: float = 0.8, replan_steps: int = 4) -> pd.DataFrame:
    """C1d: C1 on the device with forecast-based delayed charging (PLAN.md, "C5"; after Angenendt et al. 2018).

    PV surplus charges the battery only once ``safety`` x the forecast PV surplus left in the local day (from the
    current step on) no longer exceeds the room left in the battery (in kWh of PV); otherwise the surplus is exported
    as by C1. The forecast is refreshed every ``replan_steps``: PV as in C3, load the previous seven days' profile.
    Discharging is exactly C1's."""
    _check_inputs(df)
    pv, load = df["pv_kwh"].to_numpy(float), df["load_kwh"].to_numpy(float)
    n = len(df)
    day, slot, _ = _local_days(df.index)
    profiles = load_profiles(load, day, slot)
    day_end = np.zeros(day.max() + 1, dtype=int)
    day_end[day] = np.arange(n)
    p_step, cap_step = battery.power_kw * STEP_HOURS, site.export_cap_kw * STEP_HOURS
    standby = device.standby_w / 1000.0 * STEP_HOURS
    out = np.zeros((n, len(FLOW_COLUMNS) + 1))
    e = battery.soc_initial * battery.capacity_kwh
    for t0 in range(0, n, replan_steps):
        steps = np.arange(t0, day_end[day[t0]] + 1)
        pv_f = pv_forecast.forecast(t0, steps) * kwp
        surplus_f = np.maximum(pv_f - profiles[day[t0], slot[steps]], 0.0)
        remaining = np.cumsum(surplus_f[::-1])[::-1]  # forecast surplus from each step to the end of the day
        for j in range(min(replan_steps, len(steps))):
            t = t0 + j
            pv_load = min(pv[t], load[t])
            s, d = pv[t] - pv_load, load[t] - pv_load
            room = max(battery.e_max - e, 0.0) / device.eta_charge
            ch = min(s, p_step, room) if safety * remaining[j] <= room + 1e-9 else 0.0
            e += ch * device.eta_charge
            pv_exp = min(s - ch, cap_step)
            dis = device.ac_to_deliver(min(d, p_step), max(e - battery.e_min, 0.0))
            e -= device.discharge_dc_kwh(dis)
            idle = ch <= 1e-12 and dis <= 1e-12
            out[t] = [pv_load, ch, pv_exp, s - ch - pv_exp, dis, 0.0, d - dis, 0.0, e, standby if idle else 0.0]
    return pd.DataFrame(out, index=df.index, columns=[*FLOW_COLUMNS, "standby"])
