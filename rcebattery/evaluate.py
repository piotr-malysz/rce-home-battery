"""Backtest, stage 1: C0, C1 and C* on quarter-hour RCE (PLAN.md, "Evaluation").

Period 2025-10-01 to 2026-11-30 (Europe/Warsaw). Results are reported for the 12 months 2025-12-01 to 2026-11-30;
October and November 2025 are warm-up for the deposit ledger and the battery.

Inputs:
- RCE from the PSE API (quarter-hour since 2025-10-01); only C* sees future prices;
- load: the 74 HTW Berlin profiles placed on the period by weekday and day of year (``data.map_profiles``);
- PV: Open-Meteo archive plane-of-array irradiance for Warsaw (35 deg, south) through a NOCT model scaled to PVGIS
  (``PV_SCALE``, from ``analysis/pv_check.py``);
- sizing: PV kWp = 1.0 or 1.5 x the household's annual MWh (both reported); battery 10 kWh / 5 kW (the PME2
  floor), SoC 5-100 %;
- tariff: G11 2026, energy 0.62 and distribution 0.40 PLN/kWh gross (mean variable distribution rate of the five
  largest operators); net-billing at max(RCE, 0) x 1.23 on hourly-balanced energy, deposit usable from the next
  month for 12 months, refund cap 30 %; the capacity charge by import tier; other fixed charges omitted.

Controllers, all scored on the same plant and ageing models:
- C0 no battery; C1 greedy, run on each device of ``plant.DEVICES``;
- C*: the perfect-foresight LP, planned on constant efficiencies with exports valued at lambda_m x max(RCE, 0) x
  1.23, lambda_m being the marginal value of a PLN of deposit credited in calendar month m (``tariffs.
  marginal_deposit_value``: 1 if that month's lot is used or refunded in full, 0.24 if its rest exceeds the refund
  cap), iterated on its own ledger from C1's, the cheapest of up to five plans kept (``cstar_plan``); then executed on
  each device. Three marginal ageing costs in the objective: none (``Cstar_0``), the headline model's (``Cstar_head``,
  naumann_lfp lab) and the highest of the field check (``Cstar_high``, lfp_250ah field). A benchmark, not a bound.

Corrections of 2026-12-11 (PLAN.md, "Corrections after the review, design"): battery power at most 2.2 x PV power,
PME2 only from 10 kWh and 2 kWh per kWp, steady state by calendar years. Second corrections of 2026-12-12 ("Second
corrections, design"): hourly balancing, deposit from the next month, capacity charge tiers, C* passes by bill plus
ageing, the MPC reserve up to the next planned charge.

Scoring per sizing, household, controller and device: the yearly cash cost in steady state, i.e. the third year when
the report window's meter flows and prices are repeated three times, so that deposit lots are used, refunded or
forfeited as the rules say and no open balance needs a value; saving against C0; equivalent full cycles; and, from
the window's SoC path repeated for 10 years with self-heating, the mean yearly fade (naumann_lfp under all three
scenarios for every controller and device; the BLAST models, lab and field, for C1 and Cstar_head on the median
device). The yearly ageing cost is the replacement cost times fade / 20 %. NPV over 10 years for capex scenarios,
with and without the PME2 subsidy (``economics.npv``: saving scales with state of health, replacement at 80 %).
"""

from __future__ import annotations

import functools
import pickle
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import STEP_HOURS
from .ageing import SCALAR_SCENARIOS, cell_temperature, life_at, simulate_life, wear_cost_per_kwh
from .controllers import Battery, Site, greedy, grid_flows, no_battery, perfect_foresight
from .data import map_profiles
from .economics import Investment, npv
from .plant import DEVICES, execute
from .tariffs import (
    ImportTariff,
    NetBillingRules,
    balance_hourly,
    capacity_fee_yearly,
    hourly_export_price,
    marginal_deposit_value,
    settle,
)

PERIOD = ("2025-10-01", "2026-11-30")
REPORT = ("2025-12-01", "2026-11-30")
DEV_PERIOD = ("2024-08-01", "2025-09-30")  # the development data of the C3 revision protocol
DEV_REPORT = ("2024-10-01", "2025-09-30")
DEV_INPUTS = Path("data/dev_inputs.pkl")  # per household: pv_kwh per kWp, load_kwh, rce on DEV_PERIOD
MAX_POWER_PER_KWP = 2.2  # battery power up to 2.2 x PV power without summing (RES act, from 2026-12-01)
TZ = "Europe/Warsaw"
LAT, LON = 52.23, 21.01
PV_SCALE = 0.980  # refitted 2026-12-11 with hour-mean temperatures (analysis/pv_check.py; was 0.981)
HEADLINE = ("naumann_lfp", "lab")
HIGH = ("lfp_250ah", "field")
EVAL_DEVICE = "median"
ROOM_C = 20.0
YEARS = 10


HIGH_MARGINAL_SHARE = 0.84  # lfp_250ah field: elasticity 0.835 (analysis/marginal_wear.py, median of five)


@dataclass(frozen=True)
class Config:
    battery_kwh: float = 10.0
    battery_kw: float = 5.0
    soc_min: float = 0.05
    pv_sizings: tuple[float, ...] = (1.0, 1.5)  # kWp per MWh of annual load
    energy_price: float = 0.62
    distribution: float = 0.40
    capex_per_kwh: tuple[float, ...] = (1500.0, 2000.0, 2500.0, 3000.0)
    central_capex_per_kwh: float = 2000.0
    replacement_share: float = 0.7
    discount_rate: float = 0.05
    end_of_life_fade: float = 0.20
    # cycle fade per EFC (fraction) of the field check, fleet medians (results/fieldcheck/fade.csv): the AVERAGE over
    # ten years
    cycle_fade_per_efc: dict = field(default_factory=lambda: {HEADLINE: 2.55e-5, HIGH: 8.74e-5})
    # marginal / average cycle fade: the elasticity of ten-year cycle loss to throughput (review of 2026-12-11, Q4-5).
    # Naumann's square-root law gives 0.5 at constant stress, 0.513 measured; BLAST lfp_250ah 0.835
    # (analysis/marginal_wear.py, results/review/marginal_wear.json).
    cycle_marginal_share: dict = field(default_factory=lambda: {HEADLINE: 0.51, HIGH: HIGH_MARGINAL_SHARE})

    @property
    def replacement_cost_per_kwh(self) -> float:
        return self.replacement_share * self.central_capex_per_kwh

    def wear_cost(self, combo: tuple[str, str]) -> float:
        """Marginal ageing cost of discharging a kWh, for the planners: the average cost of a cycle times the
        elasticity of cycle loss to throughput (before 2026-12-11 the average itself)."""
        return self.cycle_marginal_share[combo] * self.wear_cost_average(combo)

    def wear_cost_average(self, combo: tuple[str, str]) -> float:
        return wear_cost_per_kwh(self.replacement_cost_per_kwh, self.cycle_fade_per_efc[combo],
                                 self.end_of_life_fade)

    def import_price(self) -> float:
        """G11 energy plus variable distribution, PLN/kWh gross."""
        return self.energy_price + self.distribution


def pme2_eligible(capacity_kwh: float, pv_kwp: float) -> bool:
    """PME2 (call of 2026-10-20) funds a battery of at least 10 kWh and at least 2 kWh per kWp of the PV it serves
    (review of 2026-12-11, Q27)."""
    return capacity_kwh >= 10.0 - 1e-9 and capacity_kwh >= 2.0 * pv_kwp - 1e-9


def pme2_subsidy(capex_pln: float, capacity_kwh: float, pv_kwp: float) -> float:
    """PME2 for a net-billing prosumer: the lowest of 30 % of eligible cost, 800 PLN/kWh and 16 000 PLN, if eligible."""
    if not pme2_eligible(capacity_kwh, pv_kwp):
        return 0.0
    return min(0.30 * capex_pln, 800.0 * capacity_kwh, 16_000.0)


def make_battery(capacity_kwh: float, power_kw: float, pv_kwp: float, cfg: "Config") -> Battery:
    """A battery whose power stays within ``MAX_POWER_PER_KWP`` x the PV power (review of 2026-12-11, Q23)."""
    return Battery(capacity_kwh=capacity_kwh, power_kw=min(power_kw, MAX_POWER_PER_KWP * pv_kwp),
                   soc_min=cfg.soc_min, soc_initial=cfg.soc_min)


def steady_state(grid: pd.DataFrame, rce: pd.Series, tariff: ImportTariff, rules: NetBillingRules,
                 years: int = 3) -> dict:
    """Yearly bill in steady state: the meter flows and prices of one year repeated ``years`` times; the last year's
    cash (refunds included) is the cost. Also the marginal deposit value by calendar month, from the last 12 lots
    that expired inside the bill (with the deposit assigned in the next month, the second year's last lot expires
    only after the third year). The capacity charge by import tier is added when ``rules.capacity_fee``."""
    parts, prices = [], []
    for k in range(years):  # by calendar years, in UTC (review of 2026-12-11, Q32: 730 days put 2028 a day early)
        parts.append(grid.set_axis(_add_years(grid.index, k)))
        prices.append(rce.set_axis(_add_years(rce.index, k)))
    flows = pd.concat(parts)
    if tariff.varies:  # time-varying rates repeat with the window
        tariff = ImportTariff(
            energy_price=pd.Series(np.tile(tariff.energy_price_series(grid.index).to_numpy(), years), index=flows.index),
            distribution_variable=pd.Series(np.tile(tariff.distribution_series(grid.index).to_numpy(), years),
                                            index=flows.index),
            fixed_monthly=tariff.fixed_monthly)
    bill = settle(flows, pd.concat(prices), tariff, rules)
    last = bill.iloc[-12:]
    lots = bill.attrs["lots"]
    lots = lots[~lots["open"].astype(bool)].iloc[-12:]
    lam_m = marginal_deposit_value(bill, rules).loc[lots.index]
    credited = float(last["deposit_credit"].sum())
    settled = balance_hourly(grid) if rules.netting == "hour" else grid
    fee = capacity_fee_yearly(float(settled["import_kwh"].sum())) if rules.capacity_fee else 0.0
    return {"cost_pln": float(last["cash_paid"].sum()) + fee, "capacity_fee_pln": fee,
            "refund_pln": float(last["refund"].sum()),
            "forfeited_pln": float(last["forfeited"].sum()), "deposit_credit_pln": credited,
            "lambda": (float(last["deposit_used"].sum() + last["refund"].sum()) / credited) if credited > 0 else 1.0,
            "lambda_by_month": pd.Series(lam_m.to_numpy(), index=[p.month for p in lam_m.index])}


def _add_years(index: pd.DatetimeIndex, k: int) -> pd.DatetimeIndex:
    return (index.tz_convert("UTC") + pd.DateOffset(years=k)).tz_convert(index.tz) if k else index


def _window(index: pd.DatetimeIndex, report: tuple[str, str] = REPORT) -> np.ndarray:
    return ((index >= pd.Timestamp(report[0], tz=TZ))
            & (index < pd.Timestamp(report[1], tz=TZ) + pd.Timedelta(days=1)))


def _score(df: pd.DataFrame, flows: pd.DataFrame, tariff: ImportTariff, rules: NetBillingRules,
           report: tuple[str, str] = REPORT) -> dict:
    win = _window(df.index, report)
    g = grid_flows(flows).loc[win]
    ss = steady_state(g, df.loc[win, "rce"], tariff, rules)
    if rules.netting == "hour":  # report the quantities settled (second corrections, design 1)
        g = balance_hourly(g)
    return {**{k: v for k, v in ss.items() if k != "lambda_by_month"}, "_lambda_by_month": ss["lambda_by_month"],
            "import_kwh": float(g["import_kwh"].sum()), "export_kwh": float(g["export_kwh"].sum()),
            "battery_export_kwh": float(flows.loc[win, "dis_exp"].sum()),
            "standby_kwh": float(flows.loc[win, "standby"].sum()) if "standby" in flows else 0.0}


# --- Causal deposit values (review of 2026-12-11, Q13) ------------------------------------------------------------------

def build_dev_inputs(htw_zip: Path, path: Path = DEV_INPUTS) -> None:
    """Every household's inputs on the development data (``DEV_PERIOD``): PV per kWp, load, RCE. Pickled once for the
    workers; the HTW profiles stay under data/ (not redistributed)."""
    from .data import hold_steps, htw_households, map_profiles, open_meteo_tilted, pv_from_weather, rce

    prices = rce(*DEV_PERIOD)
    pv = hold_steps(pv_from_weather(open_meteo_tilted(LAT, LON, *DEV_PERIOD), scale=PV_SCALE), prices.index)
    load = htw_households(Path(htw_zip))
    loads = map_profiles(load, prices.index)
    frames = {h: pd.DataFrame({"pv_kwh": pv.to_numpy(), "load_kwh": loads[h].to_numpy(), "rce": prices.to_numpy()},
                              index=prices.index) for h in load.columns}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(frames))


@functools.lru_cache(maxsize=1)
def _dev_inputs() -> dict:
    if not DEV_INPUTS.exists():
        raise FileNotFoundError(f"{DEV_INPUTS} missing: run `rcebat dev-inputs --htw-zip ...` first")
    return pickle.loads(DEV_INPUTS.read_bytes())


def causal_lambda(name: str, kwp: float, battery: Battery, tariff_name: str = "G11", spread: float = 1.0,
                  rules: NetBillingRules | None = None) -> pd.Series:
    """Marginal deposit value by calendar month that a household learns before the scored year: C1's ledger, in
    steady state, on the development year (``DEV_REPORT``: same household, PV size, battery and tariff, that year's
    weather and RCE, the spread scaled by ``spread`` as in the scenario), under ``rules`` (default: the rules of the
    main run). Replaces the scored year's own C1 ledger, which the causal controllers used before 2026-12-11."""
    dv = _dev_inputs()[name]
    price = dv["rce"] if spread == 1.0 else compress_spread(dv["rce"], spread)
    d = dv.assign(pv_kwh=dv["pv_kwh"] * kwp, rce=price)
    flows = greedy(d, battery, Site(export_cap_kw=kwp), DEVICES[EVAL_DEVICE])
    rules = NetBillingRules() if rules is None else rules
    return _score(d, flows, make_tariff(tariff_name, price), rules, DEV_REPORT)["_lambda_by_month"].fillna(1.0)


# --- C*: deposit values iterated on its own ledger (review of 2026-12-11, Q8) -------------------------------------------

CSTAR_PASSES = 5


def cstar_plan(d: pd.DataFrame, battery: Battery, site: Site, imp_s: pd.Series, lam0: pd.Series,
               tariff: ImportTariff, rules: NetBillingRules, wear: float, battery_export: bool = True,
               passes: int = CSTAR_PASSES, cfg: "Config | None" = None,
               cap_deficit: bool = True) -> tuple[pd.DataFrame, pd.Series]:
    """The perfect-foresight plan with exports valued at lambda_m x 1.23 x the hour's mean of max(RCE, 0) (hourly
    balancing), lambda_m re-read from each plan's own steady-state ledger. The iteration can cycle between plans, so
    up to ``passes`` plans are made (stopping when a deposit-value set repeats) and the one with the lowest bill plus
    headline ageing cost on the median device is kept (second review, point 6: was the bill alone). Returns that plan
    and the deposit values it was made with. ``cap_deficit``: the LP hull of ``controllers._lp_window``."""
    cfg = cfg or Config()
    full_value = (hourly_export_price(d["rce"]) if rules.netting == "hour" else np.maximum(d["rce"], 0.0)) \
        * rules.correction_factor
    month_of = d.index.month
    win = _window(d.index)
    first = int(np.argmax(win))
    cap = battery.capacity_kwh
    lam, tried, best = lam0.fillna(1.0), [], None
    for _ in range(passes):
        price = pd.Series(lam.reindex(month_of).fillna(1.0).to_numpy(), index=d.index) * full_value
        plan = perfect_foresight(d, battery, site, imp_s, price, wear_cost_per_kwh=wear, battery_export=battery_export,
                                 cap_deficit=cap_deficit)
        flows = execute(d, plan, battery, site, DEVICES[EVAL_DEVICE])
        sc = _score(d, flows, tariff, rules)
        soc0 = float(flows["soc"].iloc[first - 1]) / cap if first > 0 else cfg.soc_min
        fade = _ageing(flows, win, cap, soc0, [HEADLINE])[0]["fade_pp_per_year"]
        total = sc["cost_pln"] + cap * cfg.replacement_cost_per_kwh * fade / 100.0 / cfg.end_of_life_fade
        if best is None or total < best[0] - 1e-9:
            best = (total, plan, lam)
        tried.append(lam)
        lam = sc["_lambda_by_month"].fillna(1.0)
        if any(np.allclose(lam.to_numpy(), x.reindex(lam.index).fillna(1.0).to_numpy()) for x in tried):
            break
    return best[1], best[2]


def _ageing(flows: pd.DataFrame, win: np.ndarray, cap: float, soc_start: float, combos) -> list[dict]:
    soc = np.r_[soc_start, flows.loc[win, "soc"].to_numpy() / cap]
    cell_kw = (flows.loc[win, ["pv_ch", "grid_ch", "dis_load", "dis_exp"]].sum(axis=1)).to_numpy() / STEP_HOURS
    temp = ROOM_C + cell_temperature(cell_kw, cap, 0.0, STEP_HOURS * 3600.0)
    efc = float(np.abs(np.diff(soc)).sum() / 2.0)
    rows = []
    for model, scen in combos:
        life = simulate_life(soc, STEP_HOURS * 3600.0, temp, YEARS, model, SCALAR_SCENARIOS[scen][model])
        last = life_at(life, YEARS)
        rows.append({"model": model, "scenario": scen, "efc_per_year": efc, "mean_soc": float(soc.mean()),
                     "fade_pp_per_year": 100 * last["fade"] / YEARS, "fade_y1_pp": 100 * life_at(life, 1.0)["fade"],
                     "calendar_share": last["calendar_fade"] / last["fade"] if last["fade"] > 0 else np.nan})
    return rows


NAUMANN_COMBOS = [("naumann_lfp", s) for s in ("lab", "pack", "field")]
ALL_COMBOS = NAUMANN_COMBOS + [(m, s) for m in ("lfp_250ah", "lfp_sony_murata") for s in ("lab", "field")]
FULL_AGEING = {"C1", "Cstar_head"}  # controllers aged with every model on the median device


def run_household(name: str, df: pd.DataFrame, cfg: Config = Config()) -> tuple[list[dict], list[dict]]:
    """All sizings, controllers, devices and ageing combinations for one household. ``df``: pv_kwh per kWp,
    load_kwh, rce."""
    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index)
    win = _window(df.index)
    first = int(np.argmax(win))
    runs, ageing = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp,
                "battery_kw": battery.power_kw}

        def soc_start(flows, battery=battery):
            return float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh if first > 0 else cfg.soc_min

        def add(label, dev_name, flows, extra=None, base=base, d=d, battery=battery, soc_start=soc_start):
            sc = _score(d, flows, tariff, rules)
            lam_m = sc.pop("_lambda_by_month")
            runs.append({**base, "controller": label, "device": dev_name, **(extra or {}), **sc})
            if label != "C0":
                combos = ALL_COMBOS if (dev_name == EVAL_DEVICE and label in FULL_AGEING) else NAUMANN_COMBOS
                ageing.extend({**base, "controller": label, "device": dev_name, **r}
                              for r in _ageing(flows, win, battery.capacity_kwh, soc_start(flows), combos))
            return lam_m

        add("C0", "-", no_battery(d, site))
        lam_c1 = None
        for dev_name, dev in DEVICES.items():
            lam = add("C1", dev_name, greedy(d, battery, site, dev))
            if dev_name == EVAL_DEVICE:
                lam_c1 = lam
        for label, wear in (("Cstar_0", 0.0), ("Cstar_head", cfg.wear_cost(HEADLINE)),
                            ("Cstar_high", cfg.wear_cost(HIGH))):
            plan, plan_lam = cstar_plan(d, battery, site, imp_p, lam_c1, tariff, rules, wear, cfg=cfg)
            for dev_name, dev in DEVICES.items():
                add(label, dev_name, execute(d, plan, battery, site, dev),
                    {"wear_cost": wear, "months_export_capped": int((plan_lam < 1).sum())})
    c0 = {(r["pv_sizing"]): r["cost_pln"] for r in runs if r["controller"] == "C0"}
    for r in runs:
        r["saving_pln"] = c0[r["pv_sizing"]] - r["cost_pln"]
    return runs, ageing


def economics(runs: pd.DataFrame, ageing: pd.DataFrame, cfg: Config = Config()) -> pd.DataFrame:
    """Yearly net value after ageing, and NPV for each capex scenario, with and without the PME2 subsidy."""
    keys = ["household", "pv_sizing", "controller", "device"]
    a = ageing.merge(runs[keys + ["saving_pln"]], on=keys)
    a["ageing_cost_pln"] = (cfg.battery_kwh * cfg.replacement_cost_per_kwh * a["fade_pp_per_year"] / 100.0
                            / cfg.end_of_life_fade)
    a["net_value_pln"] = a["saving_pln"] - a["ageing_cost_pln"]
    rows = []
    for _, r in a.iterrows():
        for capex in cfg.capex_per_kwh:
            total = capex * cfg.battery_kwh
            for sub in (False, True):
                inv = Investment(capex_pln=total,
                                 subsidy_pln=pme2_subsidy(total, cfg.battery_kwh, r["pv_kwp"]) if sub else 0.0,
                                 discount_rate=cfg.discount_rate, years=YEARS, replacement_soh=1 - cfg.end_of_life_fade,
                                 replacement_cost_share=cfg.replacement_share)
                rows.append({"household": r["household"], "pv_sizing": r["pv_sizing"],
                             "controller": r["controller"], "device": r["device"],
                             "model": r["model"], "scenario": r["scenario"], "capex_per_kwh": capex, "subsidy": sub,
                             **npv(r["saving_pln"], r["fade_pp_per_year"] / 100.0, inv)})
    return a, pd.DataFrame(rows)


def _job(args):
    name, df, cfg = args
    return run_household(name, df, cfg)


def run(inputs: dict[str, pd.DataFrame], cfg: Config = Config(), workers: int = 2) -> dict:
    jobs = [(name, df, cfg) for name, df in inputs.items()]
    if workers <= 1:
        results = [_job(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_job, jobs))
    runs = pd.DataFrame([r for rs, _ in results for r in rs])
    ageing = pd.DataFrame([a for _, ag in results for a in ag])
    valued, npvs = economics(runs, ageing, cfg)
    return {"runs": runs, "ageing": valued, "npv": npvs, "config": cfg}


def build_inputs(load_15min: pd.DataFrame, rce: pd.Series, pv_per_kwp: pd.Series) -> dict[str, pd.DataFrame]:
    """One frame per household on the RCE index: mapped load, PV per kWp, RCE."""
    idx = rce.index
    loads = map_profiles(load_15min, idx)
    pv = pv_per_kwp.reindex(idx).fillna(0.0)
    return {c: pd.DataFrame({"pv_kwh": pv.to_numpy(), "load_kwh": loads[c].to_numpy(), "rce": rce.to_numpy()},
                            index=idx) for c in loads.columns}


# --- Report ----------------------------------------------------------------------------------------------------------

CONTROLLERS = ["C1", "Cstar_0", "Cstar_head", "Cstar_high"]


def _md(frame: pd.DataFrame, floatfmt: str = "{:,.0f}") -> str:
    cols = list(frame.columns)
    head = "| " + " | ".join(str(c) for c in cols) + " |\n|" + "|".join("---" for _ in cols) + "|\n"
    body = ""
    for _, r in frame.iterrows():
        cells = [floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v) for v in r]
        body += "| " + " | ".join(cells) + " |\n"
    return head + body


def _miq(s: pd.Series, fmt: str = "{:,.0f}") -> str:
    return f"{fmt.format(s.median())} ({fmt.format(s.quantile(0.25))} to {fmt.format(s.quantile(0.75))})"


def input_stats(inputs: dict[str, pd.DataFrame]) -> dict:
    df = next(iter(inputs.values()))
    w = df.loc[REPORT[0]:REPORT[1]]
    r = w["rce"]
    h = r.index.hour
    daily = pd.DataFrame({"mid": r[(h >= 10) & (h < 15)].groupby(r[(h >= 10) & (h < 15)].index.date).min(),
                          "eve": r[(h >= 17) & (h < 22)].groupby(r[(h >= 17) & (h < 22)].index.date).max()})
    loads = pd.Series({k: v.loc[REPORT[0]:REPORT[1], "load_kwh"].sum() / 1000 for k, v in inputs.items()})
    return {"rce_mean": float(r.mean()), "rce_negative_share": float((r < 0).mean()),
            "spread_median": float((daily["eve"] - daily["mid"]).median()),
            "pv_kwh_per_kwp": float(w["pv_kwh"].sum()), "load_mwh_median": float(loads.median()),
            "quarter_hours": int(len(w))}


def _sizing_section(runs, ag, nv, cfg, sizing) -> str:
    runs, ag, nv = (t[t["pv_sizing"] == sizing] for t in (runs, ag, nv))
    m = runs[runs["device"] == EVAL_DEVICE]
    c0 = runs[runs["controller"] == "C0"]
    sav = []
    for c in CONTROLLERS:
        row = {"controller": c}
        for d in DEVICES:
            row[f"saving, {d} device"] = _miq(runs[(runs["controller"] == c) & (runs["device"] == d)]["saving_pln"])
        g = m[m["controller"] == c]
        row["battery export, kWh"] = f"{g['battery_export_kwh'].median():,.0f}"
        row["lambda"] = f"{g['lambda'].median():.2f}"
        row["forfeited, PLN"] = f"{g['forfeited_pln'].median():,.0f}"
        sav.append(row)

    head = ag[(ag["model"] == HEADLINE[0]) & (ag["scenario"] == HEADLINE[1]) & (ag["device"] == EVAL_DEVICE)]
    netrows = []
    for c in CONTROLLERS:
        g = head[head["controller"] == c]
        netrows.append({"controller": c, "EFC/yr": f"{g['efc_per_year'].median():.0f}",
                        "mean SoC": f"{g['mean_soc'].median():.2f}",
                        "fade, pp/yr": f"{g['fade_pp_per_year'].median():.2f}",
                        "calendar share": f"{g['calendar_share'].median():.2f}",
                        "saving": _miq(g["saving_pln"]), "ageing cost": _miq(g["ageing_cost_pln"]),
                        "net value": _miq(g["net_value_pln"])})
    piv = head.pivot_table(index="household", columns="controller", values="net_value_pln")
    gainrows = [{"vs C1": c, "net value gained, PLN/yr": _miq(piv[c] - piv["C1"]),
                 "households better off": f"{((piv[c] - piv['C1']) > 0).mean():.0%}"} for c in CONTROLLERS[1:]]
    mat = ag[ag["device"] == EVAL_DEVICE].pivot_table(index=["model", "scenario"], columns="controller",
                                                    values="net_value_pln", aggfunc="median")
    mat = mat.reindex(columns=CONTROLLERS).reset_index().fillna("-")
    h4 = ag[(ag["controller"] == "C1") & (ag["device"] == EVAL_DEVICE)].groupby(["model", "scenario"])[
        "calendar_share"].median().map("{:.2f}".format).reset_index()

    nh = nv[(nv["model"] == HEADLINE[0]) & (nv["scenario"] == HEADLINE[1]) & (nv["device"] == EVAL_DEVICE)]
    npvrows = []
    for c in CONTROLLERS:
        for sub in (False, True):
            row = {"controller": c, "PME2": "yes" if sub else "no"}
            for capex in cfg.capex_per_kwh:
                g = nh[(nh["controller"] == c) & (nh["subsidy"] == sub) & (nh["capex_per_kwh"] == capex)]["npv_pln"]
                row[f"{capex:,.0f} PLN/kWh"] = f"{g.median():,.0f} ({(g > 0).mean():.0%})"
            npvrows.append(row)
    order = c0.set_index("household")["annual_mwh"].sort_values()
    med_hh = order.index[(len(order) - 1) // 2]
    h5 = nh[(nh["controller"] == "C1") & (~nh["subsidy"]) & (nh["capex_per_kwh"] == cfg.central_capex_per_kwh)]
    h5_val = float(h5.set_index("household").loc[med_hh, "npv_pln"])
    return f"""## PV {sizing:g} kWp per MWh of annual load (median {c0['pv_kwp'].median():.1f} kWp)

Bill without a battery (C0), steady state: {_miq(c0['cost_pln'])} PLN/yr; deposit lambda {c0['lambda'].median():.2f};
forfeited {c0['forfeited_pln'].median():,.0f} PLN/yr.

### Yearly bill saving against C0, PLN (median, interquartile range)

{_md(pd.DataFrame(sav))}
### After ageing: headline model ({HEADLINE[0]}, {HEADLINE[1]}), median device, PLN/yr

{_md(pd.DataFrame(netrows))}
What perfect foresight adds over C1, net of ageing:

{_md(pd.DataFrame(gainrows))}
### Net value by ageing model and scenario (median, median device, PLN/yr; BLAST models aged for C1 and Cstar_head)

{_md(mat)}
### H4: calendar share of 10-year fade under C1 (threshold 0.30)

{_md(h4)}
### NPV over 10 years, 10 kWh, headline ageing, median device (median PLN; share of households above zero)

{_md(pd.DataFrame(npvrows))}
**H5** (no subsidy, {cfg.central_capex_per_kwh:,.0f} PLN/kWh, household with the median load {med_hh}, C1): NPV
{h5_val:,.0f} PLN, {'negative' if h5_val < 0 else 'not negative'}.

"""


def summary_markdown(res: dict, stats: dict) -> str:
    runs, cfg = res["runs"], res["config"]
    n = runs["household"].nunique()
    sections = "".join(_sizing_section(runs, res["ageing"], res["npv"], cfg, z) for z in cfg.pv_sizings)
    return f"""# Backtest, stage 1: C0, C1 and C* on quarter-hour RCE

Generated by `rcebat backtest` (module `rcebattery.evaluate`). {n} HTW Berlin households placed on the calendar of
2025-10-01 to 2026-11-30; the 12 months {REPORT[0]} to {REPORT[1]} are scored in steady state (flows and prices
repeated three years, third year counted). RCE from PSE, PV from Open-Meteo weather for Warsaw, battery
{cfg.battery_kwh:g} kWh / {cfg.battery_kw:g} kW, G11 2026 tariff (energy {cfg.energy_price:.2f}, distribution
{cfg.distribution:.2f} PLN/kWh gross, plus the capacity charge by import tier), net-billing at RCE x 1.23 on
hourly-balanced energy, deposit usable from the next month for 12 months, 30 % refund cap. Ageing
cost = replacement cost ({cfg.replacement_share:.0%} of {cfg.central_capex_per_kwh:,.0f} PLN/kWh) x fade / 20 %.
Stage 1 has no forecast-driven controller, so H1 and H2 are not tested; C* is a perfect-foresight benchmark, not an
upper bound (linear deposit values, losses outside the LP, daily horizon).

## Inputs over the report window

| quantity | value |
|---|---|
| quarter-hours | {stats['quarter_hours']:,} |
| mean RCE, PLN/kWh | {stats['rce_mean']:.3f} |
| quarter-hours with negative RCE | {stats['rce_negative_share']:.1%} |
| daily evening maximum minus midday minimum RCE, median, PLN/kWh | {stats['spread_median']:.2f} |
| PV yield, kWh/kWp | {stats['pv_kwh_per_kwp']:,.0f} |
| household load, MWh/yr, median | {stats['load_mwh_median']:.2f} |

{sections}"""


def write(res: dict, stats: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["ageing"].round(5).to_csv(out_dir / "ageing.csv", index=False)
    res["npv"].round(1).to_csv(out_dir / "npv.csv.gz", index=False)  # full table, regenerable (not in git)
    keys = ["controller", "device", "model", "scenario", "capex_per_kwh", "subsidy"]
    g = res["npv"].groupby(keys)["npv_pln"]
    pd.DataFrame({"npv_median": g.median(), "share_positive": g.apply(lambda v: (v > 0).mean())}).round(3).to_csv(
        out_dir / "npv_summary.csv")
    (out_dir / "summary.md").write_text(summary_markdown(res, stats))


# --- Stage 2: causal controllers C2 and C3 ---------------------------------------------------------------------------

STAGE2_FULL_AGEING = {"C2", "C3"}


def c3_sample(annual_mwh: pd.Series) -> list[str]:
    """Stratified sample for C3 (compute): every third household by annual load, starting with the second."""
    order = annual_mwh.sort_values().index
    return list(order[1::3])


def run_household_stage2(name: str, df: pd.DataFrame, pv_forecast, cfg: Config = Config(),
                         with_c3: bool = True) -> tuple[list, list]:
    """C2 (every device) and C3 (median device) with the stage 1 scoring; C0 is rerun as the saving reference and
    C1 on the median device for the deposit values the causal controllers learn from.

    Deposit values: causal, from C1's ledger on the development year (``causal_lambda``). The registered second pass
    of C3 on ``C3_naive``'s own ledger used the scored year and is dropped (review of 2026-12-11, Q13): C3 is
    ``C3_naive``. C2's threshold is the import price; the wear of discharging is paid either way (Q6)."""
    from .mpc import c2_rule, c3_mpc

    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index).to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    threshold = cfg.import_price()  # export beats serving the house later
    month = df.index.tz_convert(TZ).month.to_numpy()
    win = _window(df.index)
    first = int(np.argmax(win))
    runs, ageing = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp,
                "battery_kw": battery.power_kw}

        def add(label, dev_name, flows, extra=None, base=base, d=d, battery=battery):
            sc = _score(d, flows, tariff, rules)
            lam_m = sc.pop("_lambda_by_month")
            runs.append({**base, "controller": label, "device": dev_name, **(extra or {}), **sc})
            if label in STAGE2_FULL_AGEING or label == "C3_naive":
                full = label in STAGE2_FULL_AGEING and dev_name == EVAL_DEVICE
                combos = ALL_COMBOS if full else NAUMANN_COMBOS
                soc0 = float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh if first > 0 else cfg.soc_min
                ageing.extend({**base, "controller": label, "device": dev_name, **r}
                              for r in _ageing(flows, win, battery.capacity_kwh, soc0, combos))
            return lam_m

        add("C0", "-", no_battery(d, site))
        add("C1", EVAL_DEVICE, greedy(d, battery, site, DEVICES[EVAL_DEVICE]))
        lam_m = causal_lambda(name, kwp, battery)
        value = (lam_m.reindex(range(1, 13)).fillna(1.0).to_numpy()[month - 1] * rules.correction_factor
                 * hourly_export_price(d["rce"]))
        for dev_name, dev in DEVICES.items():
            add("C2", dev_name, c2_rule(d, battery, site, dev, value.to_numpy(), threshold),
                {"threshold": threshold})
        if with_c3:
            c3 = c3_mpc(d, battery, site, DEVICES[EVAL_DEVICE], imp_p, lam_m, wear, pv_forecast, kwp)
            add("C3_naive", EVAL_DEVICE, c3, {"wear_cost": wear})
            add("C3", EVAL_DEVICE, c3, {"wear_cost": wear})
    c0 = {r["pv_sizing"]: r["cost_pln"] for r in runs if r["controller"] == "C0"}
    for r in runs:
        r["saving_pln"] = c0[r["pv_sizing"]] - r["cost_pln"]
    return runs, ageing


def _job2(args):
    name, df, pv_forecast, cfg, with_c3 = args
    return run_household_stage2(name, df, pv_forecast, cfg, with_c3)


def run_stage2(inputs: dict[str, pd.DataFrame], pv_forecast, cfg: Config = Config(), workers: int = 2) -> dict:
    annual = pd.Series({k: v.loc[_window(v.index), "load_kwh"].sum() for k, v in inputs.items()})
    sample = set(c3_sample(annual))
    jobs = sorted(((name, df, pv_forecast, cfg, name in sample) for name, df in inputs.items()),
                  key=lambda j: not j[4])  # long C3 jobs first
    if workers <= 1:
        results = [_job2(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_job2, jobs))
    runs = pd.DataFrame([r for rs, _ in results for r in rs])
    ageing = pd.DataFrame([a for _, ag in results for a in ag])
    valued, npvs = economics(runs, ageing, cfg)
    return {"runs": runs, "ageing": valued, "npv": npvs, "config": cfg, "c3_sample": sorted(sample)}


def _boot_median(x: np.ndarray, n: int = 2000, seed: int = 1) -> tuple[float, float]:
    """95 % interval of the median by resampling households."""
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(x, size=(n, len(x)), replace=True), axis=1)
    return float(np.quantile(meds, 0.025)), float(np.quantile(meds, 0.975))


def summary_stage2(res: dict, stage1: dict, stats: dict) -> str:
    """Stage 2 report: C2 on all households, C3 on the sample, against C1 and C* of stage 1."""
    cfg = res["config"]
    runs = pd.concat([res["runs"], stage1["runs"][stage1["runs"]["controller"].isin(["Cstar_head"])]])
    ag = pd.concat([res["ageing"], stage1["ageing"][stage1["ageing"]["controller"].isin(["Cstar_head"])]])
    head = ag[(ag["model"] == HEADLINE[0]) & (ag["scenario"] == HEADLINE[1]) & (ag["device"] == EVAL_DEVICE)]
    c1 = stage1["ageing"]
    c1 = c1[(c1["controller"] == "C1") & (c1["model"] == HEADLINE[0]) & (c1["scenario"] == HEADLINE[1])
            & (c1["device"] == EVAL_DEVICE)]
    head = pd.concat([head, c1])
    sample = res["c3_sample"]
    out = []
    for z in cfg.pv_sizings:
        h = head[head["pv_sizing"] == z]
        r = runs[(runs["pv_sizing"] == z) & (runs["device"].isin([EVAL_DEVICE]))]
        piv = h.pivot_table(index="household", columns="controller", values="net_value_pln")
        # all households: C2
        g2 = (piv["C2"] - piv["C1"]).to_numpy()
        lo, hi = _boot_median(g2)
        dev = res["runs"][(res["runs"]["pv_sizing"] == z) & (res["runs"]["controller"] == "C2")]
        devrow = " / ".join(f"{d} {dev[dev['device'] == d]['saving_pln'].median():,.0f}" for d in DEVICES)
        # sample: C3
        ps = piv.loc[sample]
        rows = []
        for c in ["C1", "C2", "C3_naive", "C3", "Cstar_head"]:
            gh = h[(h["controller"] == c) & h["household"].isin(sample)]
            gr = r[(r["controller"] == c) & r["household"].isin(sample)]
            rows.append({"controller": c, "saving": _miq(gr["saving_pln"]),
                         "battery export, kWh": f"{gr['battery_export_kwh'].median():,.0f}",
                         "forfeited, PLN": f"{gr['forfeited_pln'].median():,.0f}",
                         "lambda": f"{gr['lambda'].median():.2f}",
                         "EFC/yr": f"{gh['efc_per_year'].median():.0f}", "mean SoC": f"{gh['mean_soc'].median():.2f}",
                         "fade, pp/yr": f"{gh['fade_pp_per_year'].median():.2f}",
                         "net value": _miq(gh["net_value_pln"])})
        gains = []
        for c in [x for x in ["C2", "C3_naive", "C3"] if x in ps]:
            g = (ps[c] - ps["C1"]).to_numpy()
            lo3, hi3 = _boot_median(g)
            share = (ps[c] - ps["C1"]) / (ps["Cstar_head"] - ps["C1"])
            gains.append({"vs C1": c, "net value gained, PLN/yr": f"{np.median(g):,.0f} ({lo3:,.0f} to {hi3:,.0f})",
                          "households better off": f"{(g > 0).mean():.0%}",
                          "share of C*'s gain": f"{share.median():.0%} ({share.quantile(0.25):.0%} to "
                                                f"{share.quantile(0.75):.0%})"})
        mat = ag[(ag["device"] == EVAL_DEVICE) & (ag["pv_sizing"] == z) & ag["household"].isin(sample)
                 & ag["controller"].isin(["C2", "C3", "Cstar_head"])]
        allc1 = stage1["ageing"]
        allc1 = allc1[(allc1["controller"] == "C1") & (allc1["device"] == EVAL_DEVICE) & (allc1["pv_sizing"] == z)
                      & allc1["household"].isin(sample)]
        mat = pd.concat([mat, allc1]).pivot_table(index=["model", "scenario"], columns="controller",
                                                  values="net_value_pln", aggfunc="median")
        mat = mat.reindex(columns=["C1", "C2", "C3", "Cstar_head"]).reset_index().fillna("-")
        out.append(f"""## PV {z:g} kWp per MWh of annual load

### C2 on all {piv.shape[0]} households (median device; saving by device: {devrow} PLN/yr)

C2 - C1, net of ageing (headline): median {np.median(g2):,.0f} PLN/yr (95 % interval of the median {lo:,.0f} to
{hi:,.0f}); {(g2 > 0).mean():.0%} of households better off. C2's battery exports, median
{r[r['controller'] == 'C2']['battery_export_kwh'].median():,.0f} kWh/yr.

### C3 on the sample of {len(sample)} households (median device, headline ageing, PLN/yr)

{_md(pd.DataFrame(rows))}
{_md(pd.DataFrame(gains))}
Share of C*'s gain = (net value of the controller - C1) / (C* - C1), per household.

### Net value by ageing model and scenario, sample (median, PLN/yr)

{_md(mat)}
""")
    return f"""# Backtest, stage 2: causal controllers C2 and C3 on quarter-hour RCE

Generated by `rcebat backtest2` (module `rcebattery.evaluate`, controllers in `rcebattery.mpc`). Same inputs and
scoring as stage 1 (12 months {REPORT[0]} to {REPORT[1]}, steady-state bill, headline ageing {HEADLINE[0]} {HEADLINE[1]},
median device). C1 and C* are taken from stage 1 (results/backtest_stage1).
- **C2:** C1 plus battery export between 16:00 and 22:00 whenever lambda_m x 1.23 x max(RCE, 0) reaches
  {cfg.import_price():.2f} PLN/kWh (the import price; the wear of discharging is paid either way); lambda_m from C1's
  ledger on the development year. All households, all devices.
- **C3:** hourly model-predictive control with archived Open-Meteo forecasts (shortest lead out by the decision time,
  30-day bias correction), a seven-day load profile, known prices for the current day and for the next day from
  15:00 (persistence before), headline marginal wear cost. Deposit values from C1's ledger on the development year;
  `C3` = `C3_naive` (the second pass on the scored year's own ledger was dropped on 2026-12-11). Stratified sample of {len(sample)} households (every third by annual load), median device.
- Stage 2 has no quantile controller, so H1 and H2 (about C4) are not tested; the share of C*'s value recovered by
  C3 is a registered quantity reported without a threshold.

Inputs: mean RCE {stats['rce_mean']:.3f} PLN/kWh; PV {stats['pv_kwh_per_kwp']:,.0f} kWh/kWp.

""" + "".join(out)


def write_stage2(res: dict, stage1: dict, stats: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["ageing"].round(5).to_csv(out_dir / "ageing.csv", index=False)
    pd.Series(res["c3_sample"], name="household").to_csv(out_dir / "c3_sample.csv", index=False)
    (out_dir / "summary.md").write_text(summary_stage2(res, stage1, stats))


# --- C3b: the revised controller, scored once on the stage 2 test sample ---------------------------------------------

def run_household_c3b(name: str, df: pd.DataFrame, pv_forecast, options: dict, deposit: str,
                      cfg: Config = Config()) -> tuple[list, list]:
    """C3b on one household of the test sample: C0 as the saving reference, C1 for the deposit values, then C3b on the
    median device with ``options`` (see ``mpc.c3_mpc``) and deposit learning ``deposit`` ("c1", "own", "damped")."""
    from .mpc import c3_mpc

    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index).to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    runs, ageing = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp,
                "battery_kw": battery.power_kw}

        def add(label, flows, base=base):
            sc = _score(d, flows, tariff, rules)
            lam_m = sc.pop("_lambda_by_month")
            runs.append({**base, "controller": label, "device": EVAL_DEVICE if label != "C0" else "-", **sc})
            if label == "C3b":
                soc0 = float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh if first > 0 else cfg.soc_min
                ageing.extend({**base, "controller": label, "device": EVAL_DEVICE, **r}
                              for r in _ageing(flows, win, battery.capacity_kwh, soc0, ALL_COMBOS))
            return lam_m.fillna(1.0)

        add("C0", no_battery(d, site))
        add("C1", greedy(d, battery, site, dev))
        lam_c1 = causal_lambda(name, kwp, battery)  # development year (review of 2026-12-11, Q13)
        lam = lam_c1
        if deposit in ("own", "damped"):
            first_pass = _score(d, c3_mpc(d, battery, site, dev, imp_p, lam_c1, wear, pv_forecast, kwp, **options),
                                tariff, rules)["_lambda_by_month"].fillna(1.0)
            lam = first_pass if deposit == "own" else (lam_c1 + first_pass.reindex(lam_c1.index).fillna(1.0)) / 2
        add("C3b", c3_mpc(d, battery, site, dev, imp_p, lam, wear, pv_forecast, kwp, **options))
    c0 = {r["pv_sizing"]: r["cost_pln"] for r in runs if r["controller"] == "C0"}
    for r in runs:
        r["saving_pln"] = c0[r["pv_sizing"]] - r["cost_pln"]
    return runs, ageing


def _job_c3b(args):
    return run_household_c3b(*args)


def run_c3b(inputs: dict[str, pd.DataFrame], pv_forecast, options: dict, deposit: str, sample: list[str],
            cfg: Config = Config(), workers: int = 2) -> dict:
    jobs = [(name, inputs[name], pv_forecast, options, deposit, cfg) for name in sample]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_job_c3b, jobs))
    runs = pd.DataFrame([r for rs, _ in results for r in rs])
    ageing = pd.DataFrame([a for _, ag in results for a in ag])
    valued, _ = economics(runs, ageing, cfg)
    return {"runs": runs, "ageing": valued, "config": cfg, "options": options, "deposit": deposit, "sample": sample}


def summary_c3b(res: dict, stage1: dict, stage2: dict) -> str:
    """C3b against C1, C2 and C3 (stage 2) and C* (stage 1) on the same households, net of ageing."""
    sample = res["sample"]

    def head(a):
        a = a[a["household"].isin(sample) & (a["device"] == EVAL_DEVICE)]
        return a[(a["model"] == HEADLINE[0]) & (a["scenario"] == HEADLINE[1])]

    parts = [head(res["ageing"]), head(stage2["ageing"][stage2["ageing"]["controller"].isin(["C2", "C3", "C3_naive"])]),
             head(stage1["ageing"][stage1["ageing"]["controller"].isin(["C1", "Cstar_head"])])]
    h = pd.concat(parts)
    runs = pd.concat([res["runs"], stage2["runs"], stage1["runs"][stage1["runs"]["controller"] == "Cstar_head"]])
    runs = runs[runs["household"].isin(sample) & runs["device"].isin([EVAL_DEVICE])]
    out = []
    for z in res["config"].pv_sizings:
        piv = h[h["pv_sizing"] == z].pivot_table(index="household", columns="controller", values="net_value_pln")
        rows = []
        for c in ["C2", "C3_naive", "C3", "C3b"]:
            g = (piv[c] - piv["C1"]).to_numpy()
            lo, hi = _boot_median(g)
            share = (piv[c] - piv["C1"]) / (piv["Cstar_head"] - piv["C1"])
            rr = runs[(runs["pv_sizing"] == z) & (runs["controller"] == c)]
            rows.append({"vs C1": c, "net value gained, PLN/yr": f"{np.median(g):,.0f} ({lo:,.0f} to {hi:,.0f})",
                         "better off": f"{(g > 0).mean():.0%}", "share of C*'s gain": f"{share.median():.0%}",
                         "battery export, kWh": f"{rr['battery_export_kwh'].median():,.0f}",
                         "grid import, kWh": f"{rr['import_kwh'].median():,.0f}",
                         "forfeited, PLN": f"{rr['forfeited_pln'].median():,.0f}"})
        d3 = (piv["C3b"] - piv["C3"]).to_numpy()
        lo, hi = _boot_median(d3)
        a = res["ageing"][(res["ageing"]["pv_sizing"] == z) & res["ageing"]["household"].isin(sample)]
        mat = a.groupby(["model", "scenario"])["net_value_pln"].median().round(0).reset_index()
        out.append(f"""## PV {z:g} kWp per MWh of annual load

{_md(pd.DataFrame(rows))}
C3b - C3: median {np.median(d3):,.0f} PLN/yr (95 % interval of the median {lo:,.0f} to {hi:,.0f}); better for
{(d3 > 0).mean():.0%} of households.

C3b net value by ageing model and scenario (median, PLN/yr):

{_md(mat)}
""")
    opts = ", ".join(f"{k}={v}" for k, v in res["options"].items()) or "none"
    return f"""# C3b on the test period (scored once)

C3b = C3 with {opts}; deposit learning: {res['deposit']}. Chosen on the development run (results/c3_dev) by the rule
registered in PLAN.md, then run once on the stage 2 test sample ({len(sample)} households, {REPORT[0]} to
{REPORT[1]}), median device, headline ageing. C1 and C* from stage 1, C2 and C3 from stage 2.

""" + "".join(out)


# --- C4: quantile forecasts, scored once; H1 and H2 with a weekly block bootstrap -------------------------------------

def _weekly_value(d: pd.DataFrame, flows: pd.DataFrame, lam_by_month: pd.Series, import_price: np.ndarray,
                  win: np.ndarray, rules: NetBillingRules) -> np.ndarray:
    """Linearised bill value per week of the report window: exports at the month's marginal deposit value, imports at
    the import price (PLN, higher is better), netted and valued as ``rules`` settle them. Weeks are 7-day blocks from
    the window's first day."""
    hourly = rules.netting == "hour"  # hourly balancing (second corrections, design 3)
    g = balance_hourly(grid_flows(flows)) if hourly else grid_flows(flows)
    month = d.index.tz_convert(TZ).month.to_numpy()
    lam = lam_by_month.reindex(range(1, 13)).fillna(1.0).to_numpy()[month - 1]
    price = hourly_export_price(d["rce"]) if hourly else np.maximum(d["rce"], 0.0)
    v = (g["export_kwh"].to_numpy() * lam * rules.correction_factor * price.to_numpy()
         - g["import_kwh"].to_numpy() * import_price)[win]
    week = np.arange(v.size) // (7 * 96)
    return np.bincount(week, weights=v)


def run_household_c4(name: str, df: pd.DataFrame, pv_forecast, options: dict, cfg: Config = Config()):
    """C0, C1, C3b and C4 on one household of the test sample (median device): runs, ageing and weekly values."""
    from .mpc import c3_mpc

    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index).to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    floor = "import"  # the step's import price (review of 2026-12-11, Q6)
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    runs, ageing, weekly = [], [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp,
                "battery_kw": battery.power_kw}

        def add(label, flows, base=base, d=d):
            sc = _score(d, flows, tariff, rules)
            lam_m = sc.pop("_lambda_by_month")
            runs.append({**base, "controller": label, "device": EVAL_DEVICE if label != "C0" else "-", **sc})
            weekly.append({**base, "controller": label,
                           "weeks": _weekly_value(d, flows, lam_m, imp_p, win, rules).round(4).tolist()})
            if label != "C0":
                soc0 = float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh if first > 0 else cfg.soc_min
                combos = ALL_COMBOS if label in ("C3b", "C4") else NAUMANN_COMBOS
                ageing.extend({**base, "controller": label, "device": EVAL_DEVICE, **r}
                              for r in _ageing(flows, win, battery.capacity_kwh, soc0, combos))
            return lam_m.fillna(1.0)

        add("C0", no_battery(d, site))
        add("C1", greedy(d, battery, site, dev))
        lam_c1 = causal_lambda(name, kwp, battery)  # development year (review of 2026-12-11, Q13)
        add("C3b", c3_mpc(d, battery, site, dev, imp_p, lam_c1, wear, pv_forecast, kwp, export_floor=floor))
        add("C4", c3_mpc(d, battery, site, dev, imp_p, lam_c1, wear, pv_forecast, kwp, **options))
    c0 = {r["pv_sizing"]: r["cost_pln"] for r in runs if r["controller"] == "C0"}
    for r in runs:
        r["saving_pln"] = c0[r["pv_sizing"]] - r["cost_pln"]
    return runs, ageing, weekly


def _job_c4(args):
    return run_household_c4(*args)


def run_c4(inputs: dict[str, pd.DataFrame], pv_forecast, options: dict, sample: list[str], cfg: Config = Config(),
           workers: int = 2) -> dict:
    jobs = [(name, inputs[name], pv_forecast, options, cfg) for name in sample]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_job_c4, jobs))
    runs = pd.DataFrame([r for rs, _, _ in results for r in rs])
    ageing = pd.DataFrame([a for _, ag, _ in results for a in ag])
    weekly = pd.DataFrame([w for _, _, wk in results for w in wk])
    valued, _ = economics(runs, ageing, cfg)
    return {"runs": runs, "ageing": valued, "weekly": weekly, "config": cfg, "options": options, "sample": sample}


def week_seasons(n_weeks: int, start: str = REPORT[0]) -> np.ndarray:
    """Season of each 7-day block from ``start`` (0 = Dec-Feb, 1 = Mar-May, 2 = Jun-Aug, 3 = Sep-Nov), by its first day."""
    month = (pd.Timestamp(start) + pd.to_timedelta(7 * np.arange(n_weeks), unit="D")).month.to_numpy()
    return (month % 12) // 3


def weekly_block_bootstrap(weekly: pd.DataFrame, net: pd.DataFrame, a: str, b: str, sizing: float,
                           n: int = 2000, seed: int = 7) -> tuple[float, float, float]:
    """Median over households of the net-value difference a - b, with a 95 % interval from resampling weeks.

    Weeks are drawn within their season (review of 2026-12-11, Q17), so every replicate keeps a year's seasonal mix.
    All households share each replicate's week draw; each household's resampled weekly difference is re-centred on
    its exact steady-state net difference (``net``: household x controller, net of ageing), so the interval reflects
    week-to-week variation of the bill and the cross-household spread together. The ageing difference is held at
    its yearly value (it is not additive over weeks)."""
    w = weekly[weekly["pv_sizing"] == sizing].set_index(["household", "controller"])["weeks"]
    hh = sorted(set(net.index) & {h for h, _ in w.index})
    da = np.array([np.asarray(w[(h, a)]) - np.asarray(w[(h, b)]) for h in hh])
    exact = (net.loc[hh, a] - net.loc[hh, b]).to_numpy()
    rng = np.random.default_rng(seed)
    nw = da.shape[1]
    season = week_seasons(nw)
    idx = np.empty((n, nw), dtype=int)
    for sea in np.unique(season):
        members = np.flatnonzero(season == sea)
        idx[:, members] = rng.choice(members, size=(n, members.size), replace=True)
    boot = exact[None, :] + da[:, idx].sum(axis=2).T - da.sum(axis=1)[None, :]
    meds = np.median(boot, axis=1)
    return float(np.median(exact)), float(np.quantile(meds, 0.025)), float(np.quantile(meds, 0.975))


def summary_c4(res: dict, stage1: dict, stage2: dict, dev_table: str = "") -> str:
    """C4 on the test sample: H1 (C4 - C1) and H2 (C4 - C3, C4 - C3b), net of headline ageing."""
    sample, cfg = res["sample"], res["config"]

    def head(a):
        a = a[a["household"].isin(sample) & (a["device"] == EVAL_DEVICE)]
        return a[(a["model"] == HEADLINE[0]) & (a["scenario"] == HEADLINE[1])]

    h_new = head(res["ageing"])
    h_old = pd.concat([head(stage2["ageing"][stage2["ageing"]["controller"] == "C3"]),
                       head(stage1["ageing"][stage1["ageing"]["controller"] == "Cstar_head"])])
    out = []
    for z in cfg.pv_sizings:
        piv = pd.concat([h_new, h_old])
        piv = piv[piv["pv_sizing"] == z].pivot_table(index="household", columns="controller", values="net_value_pln")
        rows = []
        for a, b, method in (("C4", "C1", "weekly"), ("C4", "C3b", "weekly"), ("C4", "C3", "households"),
                             ("C3b", "C1", "weekly")):
            if method == "weekly":
                med, lo, hi = weekly_block_bootstrap(res["weekly"], piv, a, b, z)
            else:
                g = (piv[a] - piv[b]).to_numpy()
                med, (lo, hi) = float(np.median(g)), _boot_median(g)
            g = piv[a] - piv[b]
            rows.append({"difference": f"{a} - {b}", "median, PLN/yr": f"{med:,.0f}",
                         "95 % interval": f"{lo:,.0f} to {hi:,.0f}", "interval from": method,
                         "households better off": f"{(g > 0).mean():.0%}"})
        share = ((piv["C4"] - piv["C1"]) / (piv["Cstar_head"] - piv["C1"])).median()
        share3b = ((piv["C3b"] - piv["C1"]) / (piv["Cstar_head"] - piv["C1"])).median()
        r = res["runs"][(res["runs"]["pv_sizing"] == z) & (res["runs"]["controller"].isin(["C1", "C3b", "C4"]))]
        beh = r.groupby("controller")[["saving_pln", "battery_export_kwh", "import_kwh", "forfeited_pln"]].median()
        ah = h_new[(h_new["pv_sizing"] == z)].groupby("controller")[["efc_per_year", "mean_soc",
                                                                      "fade_pp_per_year", "ageing_cost_pln"]].median()
        beh = beh.join(ah).round(2).reset_index()
        a_all = res["ageing"][(res["ageing"]["pv_sizing"] == z) & res["ageing"]["controller"].isin(["C3b", "C4"])]
        mat = a_all.pivot_table(index=["model", "scenario"], columns="controller", values="net_value_pln",
                                aggfunc="median").round(0).reset_index()
        out.append(f"""## PV {z:g} kWp per MWh of annual load

{_md(pd.DataFrame(rows))}
Share of C*'s gain over C1: C4 {share:.0%}, C3b {share3b:.0%}.

Behaviour (median over households; headline ageing):

{_md(beh, "{:,.2f}")}
Net value by ageing model and scenario (median, PLN/yr):

{_md(mat)}
""")
    opts = ", ".join(f"{k}={v}" for k, v in res["options"].items())
    return f"""# C4 on the test period (scored once): H1 and H2

C4 = C3b planned on quantile forecasts ({opts}); chosen on the development run (results/c4_dev) by the rule
registered in PLAN.md, run once on the stage 2 test sample ({len(sample)} households, {REPORT[0]} to {REPORT[1]}),
median device, headline ageing ({HEADLINE[0]}, {HEADLINE[1]}). C1 and C3b rerun alongside for the weekly series; C3
from stage 2 and C* from stage 1.

- **H1** (C4 earns more net value than C1): weekly block bootstrap, 53 one-week blocks drawn within their season and
  jointly for all households, 2 000 replicates, interval of the median over households.
- **H2** (C4 beats C3): against the registered C3 (interval from resampling households, since its weekly series were
  not kept) and against C3b, the same controller on point forecasts (weekly bootstrap).

""" + "".join(out) + dev_table


def write_c4(res: dict, stage1: dict, stage2: dict, out_dir: Path, dev_table: str = "") -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["ageing"].round(5).to_csv(out_dir / "ageing.csv", index=False)
    res["weekly"].to_json(out_dir / "weekly.json", orient="records")
    (out_dir / "summary.md").write_text(summary_c4(res, stage1, stage2, dev_table))


# --- C5: calendar ageing priced in the plan; C1d, delayed charging by rule (PLAN.md, "C5") ---------------------------

C5_SOC_REF = 0.37  # median mean SoC of C3b on the development year (analysis/gref_dev.py: 0.371); before
# 2026-12-11 0.35, C3b's mean SoC on the scored year (review of 2026-12-11, Q14)


def c5_options(options: dict, cfg: Config = Config()) -> dict:
    """``mpc.c3_mpc`` keyword arguments for a C5 variant: C3b's export floor, plus the calendar cost
    (``calendar_scale``, 1 = as derived, 0 = none) and ``charge_free``."""
    from .ageing import calendar_cost_lines

    opts = {k: v for k, v in options.items() if k != "calendar_scale"}
    opts.setdefault("export_floor", "import")  # the step's import price (review of 2026-12-11, Q6)
    scale = float(options.get("calendar_scale", 0.0))
    if scale > 0:
        opts["calendar_lines"] = calendar_cost_lines(cfg.battery_kwh, cfg.replacement_cost_per_kwh,
                                                     soc_min=cfg.soc_min, scale=scale, soc_ref=C5_SOC_REF)
    return opts


C5_CONTROLLERS = ("C1", "C3b", "C5", "C1d")


def run_household_c5(name: str, df: pd.DataFrame, pv_forecast, options: dict, cfg: Config = Config()):
    """C0, C1, C3b, C5 and C1d on one household of the test sample (median device): runs, ageing (all seven model
    combinations) and weekly values."""
    from .mpc import c1_delayed, c3_mpc

    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index).to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    runs, ageing, weekly = [], [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp,
                "battery_kw": battery.power_kw}

        def add(label, flows, base=base, d=d):
            sc = _score(d, flows, tariff, rules)
            lam_m = sc.pop("_lambda_by_month")
            runs.append({**base, "controller": label, "device": EVAL_DEVICE if label != "C0" else "-", **sc})
            weekly.append({**base, "controller": label,
                           "weeks": _weekly_value(d, flows, lam_m, imp_p, win, rules).round(4).tolist()})
            if label != "C0":
                soc0 = float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh if first > 0 else cfg.soc_min
                ageing.extend({**base, "controller": label, "device": EVAL_DEVICE, **r}
                              for r in _ageing(flows, win, battery.capacity_kwh, soc0, ALL_COMBOS))
            return lam_m.fillna(1.0)

        add("C0", no_battery(d, site))
        add("C1", greedy(d, battery, site, dev))
        lam_c1 = causal_lambda(name, kwp, battery)  # development year (review of 2026-12-11, Q13)
        add("C3b", c3_mpc(d, battery, site, dev, imp_p, lam_c1, wear, pv_forecast, kwp, **c5_options({}, cfg)))
        add("C5", c3_mpc(d, battery, site, dev, imp_p, lam_c1, wear, pv_forecast, kwp, **c5_options(options, cfg)))
        add("C1d", c1_delayed(d, battery, site, dev, pv_forecast, kwp))
    c0 = {r["pv_sizing"]: r["cost_pln"] for r in runs if r["controller"] == "C0"}
    for r in runs:
        r["saving_pln"] = c0[r["pv_sizing"]] - r["cost_pln"]
    return runs, ageing, weekly


def _job_c5(args):
    return run_household_c5(*args)


def run_c5(inputs: dict[str, pd.DataFrame], pv_forecast, options: dict, sample: list[str], cfg: Config = Config(),
           workers: int = 2) -> dict:
    jobs = [(name, inputs[name], pv_forecast, options, cfg) for name in sample]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_job_c5, jobs))
    runs = pd.DataFrame([r for rs, _, _ in results for r in rs])
    ageing = pd.DataFrame([a for _, ag, _ in results for a in ag])
    weekly = pd.DataFrame([w for _, _, wk in results for w in wk])
    valued, _ = economics(runs, ageing, cfg)
    return {"runs": runs, "ageing": valued, "weekly": weekly, "config": cfg, "options": options, "sample": sample}


def summary_c5(res: dict, stage1: dict, dev_table: str = "") -> str:
    """C5 and C1d on the test sample: H6 (C5 - C3b) and the other differences, net of ageing."""
    sample, cfg = res["sample"], res["config"]

    def head(a):
        a = a[a["household"].isin(sample) & (a["device"] == EVAL_DEVICE)]
        return a[(a["model"] == HEADLINE[0]) & (a["scenario"] == HEADLINE[1])]

    h_new = head(res["ageing"])
    h_star = head(stage1["ageing"][stage1["ageing"]["controller"] == "Cstar_head"])
    out = []
    for z in cfg.pv_sizings:
        piv = pd.concat([h_new, h_star])
        piv = piv[piv["pv_sizing"] == z].pivot_table(index="household", columns="controller", values="net_value_pln")
        rows = []
        for a, b in (("C5", "C3b"), ("C5", "C1"), ("C3b", "C1"), ("C1d", "C1")):
            med, lo, hi = weekly_block_bootstrap(res["weekly"], piv, a, b, z)
            g = piv[a] - piv[b]
            rows.append({"difference": f"{a} - {b}" + (" (H6)" if (a, b) == ("C5", "C3b") else ""),
                         "median, PLN/yr": f"{med:,.0f}", "95 % interval": f"{lo:,.0f} to {hi:,.0f}",
                         "households better off": f"{(g > 0).mean():.0%}"})
        shares = {c: ((piv[c] - piv["C1"]) / (piv["Cstar_head"] - piv["C1"])).median() for c in ("C3b", "C5", "C1d")}
        r = res["runs"][(res["runs"]["pv_sizing"] == z) & res["runs"]["controller"].isin(C5_CONTROLLERS)]
        beh = r.groupby("controller")[["saving_pln", "battery_export_kwh", "export_kwh", "import_kwh"]].median()
        ah = h_new[h_new["pv_sizing"] == z].groupby("controller")[["efc_per_year", "mean_soc", "fade_pp_per_year",
                                                                   "calendar_share", "ageing_cost_pln",
                                                                   "net_value_pln"]].median()
        beh = beh.join(ah).reindex(list(C5_CONTROLLERS)).round(2).reset_index()
        a_all = res["ageing"][res["ageing"]["pv_sizing"] == z]
        cmp = []
        for (model, scen), grp in a_all.groupby(["model", "scenario"]):
            p = grp.pivot_table(index="household", columns="controller", values="net_value_pln")
            d5, dd = p["C5"] - p["C3b"], p["C1d"] - p["C1"]
            cmp.append({"model": model, "scenario": scen, "C5 - C3b": round(float(d5.median())),
                        "C5 better off": f"{(d5 > 0).mean():.0%}", "C1d - C1": round(float(dd.median())),
                        "C1d better off": f"{(dd > 0).mean():.0%}", "C5 net value": round(float(p["C5"].median()))})
        out.append(f"""## PV {z:g} kWp per MWh of annual load

{_md(pd.DataFrame(rows))}
Share of C*'s gain over C1: C5 {shares['C5']:.0%}, C3b {shares['C3b']:.0%}, C1d {shares['C1d']:.0%}.

Behaviour (median over households; headline ageing):

{_md(beh, "{:,.2f}")}
Differences by ageing model and scenario (median over households, PLN/yr):

{_md(pd.DataFrame(cmp))}
""")
    opts = ", ".join(f"{k}={v}" for k, v in res["options"].items())
    return f"""# C5 and C1d on the test period (scored once): H6

C5 = C3b with the calendar ageing cost of holding energy in the plan ({opts}); chosen on the development run
(results/c5_dev) by the rule registered in PLAN.md. C1d = C1 with forecast-based delayed charging (safety 0.8).
Run once on the stage 2 test sample ({len(sample)} households, {REPORT[0]} to {REPORT[1]}), median device, headline
ageing ({HEADLINE[0]}, {HEADLINE[1]}); C1 and C3b rerun alongside for the weekly series; C* from stage 1.
Intervals: weekly block bootstrap, 53 one-week blocks drawn within their season and jointly for all households,
2 000 replicates, interval of the median over households. **H6:** C5 earns more net value than C3b after headline ageing.

""" + "".join(out) + dev_table


def write_c5(res: dict, stage1: dict, out_dir: Path, dev_table: str = "") -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["ageing"].round(5).to_csv(out_dir / "ageing.csv", index=False)
    res["weekly"].to_json(out_dir / "weekly.json", orient="records")
    (out_dir / "summary.md").write_text(summary_c5(res, stage1, dev_table))


# --- C1d across capacity, tariffs and cost (PLAN.md, "C1d across capacity, tariffs and cost, design") ----------------

def summary_c1d_sweep(h3: dict, sample: list[str], cfg: Config = Config()) -> tuple[str, pd.DataFrame]:
    """Break-even prices, best capacity and value by capacity for C1d against C1 (all households) and C3b (test
    sample), from H3 sweeps that include C1d. Returns the markdown and the per-household break-even table."""
    runs, paths = h3["runs"], h3["paths"]
    terms = h3_terms(runs, paths, cfg, horizons=(YEARS,), valuations=("valued", "proportional"))
    tab = NpvTable(terms)
    be = pd.concat([tab.break_even(s) for s in (False, True)], ignore_index=True)
    head = (be["model"] == HEADLINE[0]) & (be["scenario"] == HEADLINE[1])
    rows = []
    for z in cfg.pv_sizings:
        for ctrl, who in (("C1", "all"), ("C1d", "all"), ("C1", "sample"), ("C1d", "sample"), ("C3b", "sample")):
            f = be[head & (be["controller"] == ctrl) & (be["pv_sizing"] == z)]
            if who == "sample":
                f = f[f["household"].isin(sample)]
            if f.empty:
                continue
            row = {"PV": f"{z:g}", "controller": ctrl, "households": f["household"].nunique()}
            for val in ("valued", "proportional"):
                for pme2 in (False, True):
                    g = f[(f["valuation"] == val) & (f["pme2"] == pme2)]
                    row[f"{val}{' +PME2' if pme2 else ''}"] = f"{g['break_even'].median():,.0f}"
            rows.append(row)
    # break-even under every ageing combination, fade valued, no subsidy, all households
    mrows = []
    for (m, sc), g in be[(be["valuation"] == "valued") & ~be["pme2"]
                         & be["controller"].isin(["C1", "C1d"])].groupby(["model", "scenario"]):
        row = {"model": m, "scenario": sc}
        for z in cfg.pv_sizings:
            piv = g[g["pv_sizing"] == z].pivot_table(index="household", columns="controller", values="break_even")
            d = piv["C1d"] - piv["C1"]
            row[f"PV {z:g}: C1"] = f"{piv['C1'].median():,.0f}"
            row[f"PV {z:g}: C1d"] = f"{piv['C1d'].median():,.0f}"
            row[f"PV {z:g}: C1d higher for"] = f"{(d > 0).mean():.0%}"
        mrows.append(row)
    # best capacity at market prices
    krows = []
    for price in (1500.0, 3000.0):
        for pme2 in (False, True):
            o = tab.optimum(price, pme2)
            o = o[(o["model"] == HEADLINE[0]) & (o["scenario"] == HEADLINE[1]) & (o["controller"] == "C1d")]
            for val in ("valued", "proportional"):
                g = o[o["valuation"] == val]
                krows.append({"price, PLN/kWh": f"{price:,.0f}", "PME2": "yes" if pme2 else "no", "valuation": val,
                              "households with K* > 0": f"{(g['k_opt'] > 0).mean():.0%}",
                              "median NPV at K*": f"{g['npv_opt'].median():,.0f}"})
    # saving and net value by capacity, headline ageing, all households
    ph = paths[(paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])]
    keys = ["household", "pv_sizing", "controller", "capacity_kwh"]
    m = runs.merge(ph[keys + ["fade_pp_per_year", "mean_soc", "efc_per_year"]], on=keys)
    m = m[m["controller"].isin(["C1", "C1d"])]
    m["net_pln"] = m["saving_pln"] - (m["capacity_kwh"] * cfg.replacement_cost_per_kwh * m["fade_pp_per_year"]
                                      / 100.0 / cfg.end_of_life_fade)
    crows = []
    for z in cfg.pv_sizings:
        for cap in H3_CAPACITIES:
            g = m[(m["pv_sizing"] == z) & (m["capacity_kwh"] == cap)]
            p_s = g.pivot_table(index="household", columns="controller", values="saving_pln")
            p_n = g.pivot_table(index="household", columns="controller", values="net_pln")
            soc = g.groupby("controller")["mean_soc"].median()
            crows.append({"PV": f"{z:g}", "kWh": f"{cap:g}", "saving C1": f"{p_s['C1'].median():,.0f}",
                          "saving C1d": f"{p_s['C1d'].median():,.0f}",
                          "net gain C1d - C1": f"{(p_n['C1d'] - p_n['C1']).median():,.0f}",
                          "better off": f"{(p_n['C1d'] > p_n['C1']).mean():.0%}",
                          "mean SoC C1 / C1d": f"{soc['C1']:.2f} / {soc['C1d']:.2f}"})
    md = f"""## Capacity sweep, G11 (H3 design, C1d added)

Median break-even battery price (PLN/kWh, the highest price at which some capacity has positive NPV), headline
ageing, {YEARS} years, capex proportional to capacity as in H3. "all" = {runs.loc[runs['controller'] == 'C1d',
'household'].nunique()} households, "sample" = the {len(sample)} of the test sample.

{_md(pd.DataFrame(rows))}
Break-even under each ageing combination (fade valued, no subsidy, all households, median PLN/kWh):

{_md(pd.DataFrame(mrows))}
Best capacity for C1d at market prices (headline ageing):

{_md(pd.DataFrame(krows))}
Saving and net gain by capacity, C1d against C1 (median over all households, PLN/yr; net = saving less the yearly
ageing cost, headline):

{_md(pd.DataFrame(crows))}"""
    return md, be[head]


def write_c1d(h3: dict, tariff_res: dict, low_wear: dict, sample: list[str], out_dir: Path,
              cfg: Config = Config()) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    sweep, be = summary_c1d_sweep(h3, sample, cfg)
    be.round(1).to_csv(out_dir / "break_even.csv", index=False)
    tar = summary_tariffs(tariff_res, cfg, causal=("C1", "C1d", "C3b", "C3b-g"),
                          order=("C0", "C1", "C1d", "C3b", "C3b-g", "Cstar_head", "Cstar-g"))
    tar = tar.replace("# Import tariffs: G11, G12 and dynamic (2026 rates)", "## Import tariffs with C1d", 1)
    tar = tar.replace("\n## PV ", "\n### PV ")
    cost = summary_costs(h3, tariff_res, low_wear, cfg, sweep_controllers=("C1", "C1d", "C3b"),
                         extra=(("G11", "C1d"), ("G12", "C1d")))
    cost = cost.replace("# Cost scenarios", "## Cost scenarios with C1d", 1).replace("\n## ", "\n### ")
    (out_dir / "summary.md").write_text(f"""# C1d across capacity, tariffs and cost

Design registered in PLAN.md ("C1d across capacity, tariffs and cost, design") before the runs. C1d = C1 with
forecast-based delayed charging (safety 0.8), as tested in results/c5_test. Test period {REPORT[0]} to {REPORT[1]},
median device. Earlier results are unchanged; C1, C3b, C3b-g and C* below come from their own runs.

{sweep}

{tar}

{cost}
""")


# --- G12 per operator (PLAN.md, "G12 per operator, design") ------------------------------------------------------------

OPERATOR_ONLY = {"G11": ("C1d", "C3b"), "G12": ("C1d", "C3b-g")}
LAYOUT_TESTS = ("G12@mean+pge", "G12@mean+winter")


def operator_jobs(sample: list[str]) -> tuple[list, dict]:
    from .tariffs import OPERATORS

    names = [f"{g}@{op}" for op in OPERATORS for g in ("G11", "G12")]
    return [(h, t) for t in names for h in sample], {t: OPERATOR_ONLY[t.split("@")[0]] for t in names}


def _with_ageing(runs: pd.DataFrame, paths: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    keys = ["household", "pv_sizing", "tariff", "controller"]
    p = paths[(paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])]
    m = runs.merge(p[keys + ["fade_pp_per_year", "path"]], on=keys, how="left")
    m["ageing_cost_pln"] = (cfg.battery_kwh * cfg.replacement_cost_per_kwh * m["fade_pp_per_year"].fillna(0.0)
                            / 100.0 / cfg.end_of_life_fade)
    return m


def summary_operators(op_res: dict, layout_res: dict, base: dict, cfg: Config = Config()) -> str:
    """Per-operator G11 and G12 (rates and zone layout), and the layout tests on mean rates."""
    from .tariffs import OPERATORS

    m = _with_ageing(op_res["runs"], op_res["paths"], cfg)
    m["group"] = m["tariff"].str.split("@").str[0]
    m["operator"] = m["tariff"].str.split("@").str[1]
    out = ["""# G12 per operator

Design registered in PLAN.md ("G12 per operator, design") before the runs. 25 households of the test sample, 10 kWh /
5 kW, median device, headline ageing, local clock time. Each operator with its own 2026 rates and its seller's
prices; G12 zones as the operator sets them (PGE: 15-17 instead of 13-15 from April to September). "vs cheapest" is
against the household's cheaper tariff without a battery in the same area, G11 or G12.
"""]
    options = [("G11", "C1"), ("G11", "C1d"), ("G11", "C3b"), ("G12", "C1"), ("G12", "C1d"), ("G12", "C3b-g")]
    for z in cfg.pv_sizings:
        mz = m[m["pv_sizing"] == z]
        nob, opt_rows, best_rows = [], [], []
        for op in OPERATORS:
            mo = mz[mz["operator"] == op]
            c0 = mo[mo["controller"] == "C0"].pivot_table(index="household", columns="group", values="cost_pln")
            d = c0["G11"] - c0["G12"]
            nob.append({"operator": op, "G11 bill": f"{c0['G11'].median():,.0f}", "G12 bill": f"{c0['G12'].median():,.0f}",
                        "G12 saves": f"{d.median():,.0f}", "G12 cheaper for": f"{(d > 0).mean():.0%}"})
            best_c0 = c0.min(axis=1)
            mo = mo.join(best_c0.rename("best_c0"), on="household")
            mo = mo.assign(gain=mo["best_c0"] - mo["cost_pln"])
            mo = mo.assign(net=mo["gain"] - mo["ageing_cost_pln"])
            row = {"operator": op}
            for g, c in options:
                sel = mo[(mo["group"] == g) & (mo["controller"] == c)]
                row[f"{c} {g}"] = f"{sel['net'].median():,.0f}"
            opt_rows.append(row)
            batt = mo[mo["controller"] != "C0"]
            best = batt.loc[batt.groupby("household")["net"].idxmax()]
            combo = (best["controller"] + " " + best["group"]).value_counts(normalize=True)
            top = combo.index[0]
            c_top, g_top = top.split(" ")
            sel = mo[(mo["group"] == g_top) & (mo["controller"] == c_top)]
            terms = []
            for _, r in sel.iterrows():
                a, b = npv_terms({0.0: 0.0, cfg.battery_kwh: r["gain"]}, np.asarray(r["path"], dtype=float),
                                 cfg.battery_kwh, "proportional", YEARS, cfg)
                terms.append({"household": r["household"], "pv_sizing": z, "controller": c_top, "model": HEADLINE[0],
                              "scenario": HEADLINE[1], "valuation": "proportional", "years": YEARS,
                              "capacity_kwh": cfg.battery_kwh, "a": a, "b": b, "pv_kwp": r["pv_kwp"]})
            tab = NpvTable(pd.DataFrame(terms))
            best_rows.append({"operator": op, "best option (share of households)":
                              ", ".join(f"{k} {v:.0%}" for k, v in combo.items()),
                              "its net gain, median": f"{sel['net'].median():,.0f}",
                              "break-even, PLN/kWh": f"{tab.break_even(False)['break_even'].median():,.0f}",
                              "with PME2": f"{tab.break_even(True)['break_even'].median():,.0f}"})
        out.append(f"""
## PV {z:g} kWp per MWh

Without a battery (PLN/yr, medians):

{_md(pd.DataFrame(nob))}
With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

{_md(pd.DataFrame(opt_rows))}
Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
{YEARS} years, against the cheapest no-battery tariff, median household):

{_md(pd.DataFrame(best_rows))}""")
    # layout tests on mean rates, PV 1.0, against the standard layout of the tariff run
    lm = _with_ageing(layout_res["runs"], layout_res["paths"], cfg)
    bm = _with_ageing(base["runs"], base["paths"], cfg)
    bm = bm[(bm["tariff"] == "G12") & (bm["pv_sizing"] == 1.0) & bm["household"].isin(set(lm["household"]))]
    both = pd.concat([bm.assign(tariff="standard"), lm.assign(tariff=lm["tariff"].map(
        {"G12@mean+pge": "PGE layout", "G12@mean+winter": "winter-time clocks"}))])
    rows = []
    for lay, g in both.groupby("tariff", sort=False):
        c0 = g[g["controller"] == "C0"].set_index("household")["cost_pln"]
        row = {"layout (mean rates)": lay, "C0 bill": f"{c0.median():,.0f}"}
        for c in ("C1", "C1d", "C3b-g"):
            gc = g[g["controller"] == c].set_index("household")
            row[f"{c} saving"] = f"{gc['saving_pln'].median():,.0f}"
            row[f"{c} net"] = f"{(gc['saving_pln'] - gc['ageing_cost_pln']).median():,.0f}"
        rows.append(row)
    out.append(f"""

## Zone layout and clock basis, mean rates, PV 1.0

Same rates, different night zones: PGE's seasonal afternoon hours, and the standard layout on winter-time meter
clocks (zones one hour later on the local clock in summer). Saving against C0 on the same layout; net = saving less
headline ageing (PLN/yr, medians over households).

{_md(pd.DataFrame(rows))}
""")
    return "".join(out)


def write_operators(op_res: dict, layout_res: dict, base: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    keep = ["household", "pv_sizing", "tariff", "controller", "cost_pln", "saving_pln", "import_kwh", "export_kwh",
            "battery_export_kwh", "grid_charge_kwh"]
    pd.concat([op_res["runs"], layout_res["runs"]])[keep].round(3).to_csv(out_dir / "runs.csv", index=False)
    (out_dir / "summary.md").write_text(summary_operators(op_res, layout_res, base))


# --- NPV with residual value (PLAN.md, "NPV with residual value, design") ----------------------------------------------

def summary_residual(h3: dict, tariff_res: dict, low_wear: dict, sample: list[str], cfg: Config = Config()) -> str:
    """The NPV results with and without the residual value of the life left at the horizon: break-even prices and K*
    on the H3 sweeps, 10 kWh options against the cheapest tariff, H5. Accounting on cached runs only."""
    runs = h3["runs"]
    paths = h3["paths"][(h3["paths"]["model"] == HEADLINE[0]) & (h3["paths"]["scenario"] == HEADLINE[1])]
    tabs = {res: NpvTable(h3_terms(runs, paths, cfg, horizons=(YEARS,), valuations=("valued", "proportional"),
                                   residual=res)) for res in (False, True)}
    be = {res: pd.concat([t.break_even(pm) for pm in (False, True)], ignore_index=True) for res, t in tabs.items()}
    rows = []
    for z in cfg.pv_sizings:
        for ctrl, who in (("C1", "all"), ("C1d", "all"), ("C3b", "sample")):
            for val in ("valued", "proportional"):
                for pme2 in (False, True):
                    vals = []
                    for res in (False, True):
                        f = be[res]
                        f = f[(f["controller"] == ctrl) & (f["pv_sizing"] == z) & (f["valuation"] == val)
                              & (f["pme2"] == pme2)]
                        if who == "sample":
                            f = f[f["household"].isin(sample)]
                        vals.append(f["break_even"].median())
                    if np.isnan(vals[0]):
                        continue
                    rows.append({"PV": f"{z:g}", "controller": ctrl, "valuation": val,
                                 "PME2": "yes" if pme2 else "no", "without residual": f"{vals[0]:,.0f}",
                                 "with residual": f"{vals[1]:,.0f}", "change": f"{vals[1] - vals[0]:+,.0f}"})
    krows = []
    for price in (1500.0, 3000.0):
        for pme2 in (False, True):
            o = tabs[True].optimum(price, pme2)
            for ctrl in ("C1", "C1d", "C3b"):
                g = o[(o["controller"] == ctrl) & (o["valuation"] == "valued")]
                krows.append({"price": f"{price:,.0f}", "PME2": "yes" if pme2 else "no", "controller": ctrl,
                              "households with K* > 0": f"{(g['k_opt'] > 0).mean():.0%}"})
    # cost framework: 10 kWh options against the cheapest tariff, and best capacity on the G11 sweeps
    fins = {"without residual": FINANCE_VARIANTS["central"], "with residual": Finance(residual=True)}
    ten = _ten_kwh_options(tariff_res, low_wear, extra=(("G11", "C1d"), ("G12", "C1d")))
    ten = ten[~ten["option"].str.contains("low wear")].reset_index(drop=True)
    orows, vrows = [], []
    for label, fin in fins.items():
        terms = _point_terms(ten, fin).assign(option=ten["option"].to_numpy())
        for opt, g in terms.groupby("option", sort=False):
            for z in cfg.pv_sizings:
                gz = g[g["pv_sizing"] == z]
                row = {"option": opt, "PV": f"{z:g}", "NPV": label}
                for name in ("low", "median"):
                    fx, v = COST_SCENARIOS[name]
                    for pme2 in (False, True):
                        n = np.array([npv_cost(a, b, 10.0, fx, v, pme2, k) for a, b, k in zip(gz["a"], gz["b"], gz["pv_kwp"])])
                        row[f"{name}{' +PME2' if pme2 else ''}"] = f"{np.median(n):,.0f} ({(n > 0).mean():.0%})"
                orows.append(row)
                vrow = {"option": opt, "PV": f"{z:g}", "NPV": label}
                for fx in (2000.0, 8000.0):
                    for pme2 in (False, True):
                        v = [break_even_per_kwh(a, b, 10.0, fx, pme2, k) for a, b, k in zip(gz["a"], gz["b"], gz["pv_kwp"])]
                        vrow[f"F {fx:,.0f}{' +PME2' if pme2 else ''}"] = f"{np.median(v):,.0f}"
                vrows.append(vrow)
    srows = []
    for ctrl in ("C1", "C1d", "C3b"):
        tt = {label: _sweep_terms(runs, h3["paths"], ctrl, fin) for label, fin in fins.items()}
        for z in cfg.pv_sizings:
            row = {"controller": ctrl, "PV": f"{z:g}"}
            for label, terms in tt.items():
                for name, pme2 in (("low", False), ("low", True), ("median", True)):
                    b = _best(terms, *COST_SCENARIOS[name], pme2)
                    b = b[b["pv_sizing"] == z]
                    row[f"{name}{' +PME2' if pme2 else ''}, {label.split()[0]}"] = \
                        f"{(b['capacity_kwh'] > 0).mean():.0%}"
            srows.append(row)
    h5 = {}
    for label, fin in fins.items():
        c1 = _sweep_terms(runs, h3["paths"], "C1", fin)
        c1 = c1[c1["capacity_kwh"] == 10.0]
        h5[label] = {z: np.median([npv_cost(a, b, 10.0, *COST_SCENARIOS["median"], False, 0.0)
                                   for a, b in zip(c1[c1["pv_sizing"] == z]["a"], c1[c1["pv_sizing"] == z]["b"])])
                     for z in cfg.pv_sizings}
    h5_line = "; ".join(f"{label}: " + ", ".join(f"PV {z:g} {v:,.0f} PLN" for z, v in d.items())
                        for label, d in h5.items())
    verdict = "negative, H5 holds" if max(h5["with residual"].values()) < 0 else "not negative everywhere"
    return f"""# NPV with residual value

Design registered in PLAN.md ("NPV with residual value, design") before the calculation. Accounting on the cached
runs, no new simulation. The residual value credits, at year {YEARS}, the life left above the replacement threshold
(80 % state of health), linearly at the replacement price, discounted at {cfg.discount_rate:.0%}: 70 % of the capex
per kWh in the H3 framework, v x 0.97^10 in the cost framework. Headline ageing. C1 and C1d on {runs.loc[
runs['controller'] == 'C1d', 'household'].nunique()} households, C3b on the {len(sample)} of the test sample.

## Break-even battery price on the H3 sweeps (G11, median PLN/kWh)

{_md(pd.DataFrame(rows))}
Households with some capacity paying at market prices, with residual value (fade valued):

{_md(pd.DataFrame(krows))}
## 10 kWh against the cheapest tariff without a battery (cost framework, fade proportional)

Median NPV, PLN (share of households for which it pays):

{_md(pd.DataFrame(orows))}
Break-even battery price v*, PLN per kWh (median household):

{_md(pd.DataFrame(vrows))}
## Best capacity on G11 against no battery on G11 (cost framework, fade valued)

Share of households for which some capacity pays, without and with residual value:

{_md(pd.DataFrame(srows))}
**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, median NPV): {h5_line} - {verdict}.
"""


def write_residual(h3: dict, tariff_res: dict, low_wear: dict, sample: list[str], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.md").write_text(summary_residual(h3, tariff_res, low_wear, sample))


# --- H3: capacity sweep (PLAN.md, "H3: capacity sweep, design") ------------------------------------------------------

H3_CAPACITIES = (2.5, 5.0, 7.5, 10.0, 12.5, 15.0, 20.0)
H3_C_RATE = 0.5  # power = capacity x 0.5 per hour, so 10 kWh keeps 5 kW
H3_PRICES = (250.0, 500.0, 750.0, 1000.0, 1250.0, 1500.0, 2000.0, 2500.0, 3000.0)
H3_MARKET = (1500.0, 3000.0)
H3_YEARS = 15
H3_PATH_T = np.arange(0.0, H3_YEARS + 0.25, 0.5)  # fade path sampled every half year
VALUATIONS = ("none", "valued", "proportional", "cost")
PRIMARY = "valued"


def _fade_paths(flows: pd.DataFrame, win: np.ndarray, cap: float, soc_start: float, combos) -> list[dict]:
    """Fade over ``H3_YEARS`` from the window's SoC path repeated, sampled at ``H3_PATH_T`` (fraction lost)."""
    soc = np.r_[soc_start, flows.loc[win, "soc"].to_numpy() / cap]
    cell_kw = (flows.loc[win, ["pv_ch", "grid_ch", "dis_load", "dis_exp"]].sum(axis=1)).to_numpy() / STEP_HOURS
    temp = ROOM_C + cell_temperature(cell_kw, cap, 0.0, STEP_HOURS * 3600.0)
    efc = float(np.abs(np.diff(soc)).sum() / 2.0)
    rows = []
    for model, scen in combos:
        life = simulate_life(soc, STEP_HOURS * 3600.0, temp, H3_YEARS, model, SCALAR_SCENARIOS[scen][model])
        path = np.array([0.0] + [life_at(life, t)["fade"] for t in H3_PATH_T[1:]])
        ten = life_at(life, YEARS)
        rows.append({"model": model, "scenario": scen, "efc_per_year": efc, "mean_soc": float(soc.mean()),
                     "fade_pp_per_year": 100 * ten["fade"] / YEARS,
                     "calendar_share": ten["calendar_fade"] / ten["fade"] if ten["fade"] > 0 else np.nan,
                     "path": path.round(6).tolist()})
    return rows


def run_household_h3(name: str, df: pd.DataFrame, pv_forecast, controller: str, cfg: Config = Config()):
    """One household at every capacity of ``H3_CAPACITIES`` and both PV sizings, median device: C0 and C1, plus C3b
    when ``controller`` is "C3b" (deposit values from C1's ledger on the development year at the same capacity) or
    C1d when it is "C1d".
    Returns runs and fade paths of ``controller``."""
    from .mpc import c1_delayed, c3_mpc

    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index).to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    floor = "import"  # the step's import price (review of 2026-12-11, Q6)
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    combos = ALL_COMBOS if controller in ("C1", "C1d") else NAUMANN_COMBOS
    runs, paths = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        base = {"household": name, "pv_sizing": sizing, "annual_mwh": annual_mwh, "pv_kwp": kwp}
        c0 = _score(d, no_battery(d, site), tariff, rules)
        c0.pop("_lambda_by_month")
        runs.append({**base, "controller": "C0", "capacity_kwh": 0.0, **c0, "saving_pln": 0.0})
        for cap in H3_CAPACITIES:
            battery = make_battery(cap, H3_C_RATE * cap, kwp, cfg)
            flows = {"C1": greedy(d, battery, site, dev)}
            sc1 = _score(d, flows["C1"], tariff, rules)
            sc1.pop("_lambda_by_month")
            sc1["battery_kw"] = battery.power_kw
            scores = {"C1": sc1}
            if controller == "C3b":
                flows["C3b"] = c3_mpc(d, battery, site, dev, imp_p, causal_lambda(name, kwp, battery), wear,
                                      pv_forecast, kwp, export_floor=floor)
                scores["C3b"] = _score(d, flows["C3b"], tariff, rules)
                scores["C3b"].pop("_lambda_by_month")
            if controller == "C1d":
                flows["C1d"] = c1_delayed(d, battery, site, dev, pv_forecast, kwp)
                scores["C1d"] = _score(d, flows["C1d"], tariff, rules)
                scores["C1d"].pop("_lambda_by_month")
            for label, sc in scores.items():
                runs.append({**base, "controller": label, "capacity_kwh": cap, **sc,
                             "saving_pln": c0["cost_pln"] - sc["cost_pln"]})
            soc0 = float(flows[controller]["soc"].iloc[first - 1]) / cap if first > 0 else cfg.soc_min
            paths.extend({**base, "controller": controller, "capacity_kwh": cap, **r}
                         for r in _fade_paths(flows[controller], win, cap, soc0, combos))
    return runs, paths


def _job_h3(args):
    name, controller = args[0], args[2]
    return name, controller, run_household_h3(args[0], args[1], args[3], controller, args[4])


SOLVER_PACKAGES = ("highspy", "scipy")  # the LP solver paths of ``controllers.solve_lp``


def code_fingerprint(package: Path | None = None) -> str:
    """SHA-256 (first 16 hex digits) of the package's source files and the LP solvers' versions: any change to the
    code or the solvers changes it. Subpackages count: the vendored BLAST-Lite models in ``_blast`` age every run
    (before 2026-12-13 only the top-level files were hashed)."""
    import hashlib
    from importlib.metadata import PackageNotFoundError, version

    root = Path(__file__).parent if package is None else Path(package)
    h = hashlib.sha256()
    for f in sorted(root.rglob("*.py")):
        h.update(f.relative_to(root).as_posix().encode())
        h.update(f.read_bytes())
    for name in SOLVER_PACKAGES:
        try:
            v = version(name)
        except PackageNotFoundError:
            v = "absent"
        h.update(f"{name}=={v}".encode())
    return h.hexdigest()[:16]


def _open_cache(cache: Path) -> None:
    """Second review, point 4: a sweep cache records the code that wrote it, and runs written by other code are
    refused rather than mixed in."""
    cache.mkdir(parents=True, exist_ok=True)
    tag, fp = cache / "FINGERPRINT", code_fingerprint()
    if tag.exists():
        old = tag.read_text().strip()
        if old != fp:
            raise RuntimeError(f"{cache} was written by other code ({old}, now {fp}): move it aside")
    elif any(cache.glob("*.pkl")):
        raise RuntimeError(f"{cache} holds runs without a code fingerprint: move it aside")
    else:
        tag.write_text(fp + "\n")


def run_h3(inputs: dict[str, pd.DataFrame], pv_forecast, jobs: list[tuple[str, str]], cache: Path,
           cfg: Config = Config(), workers: int = 2) -> dict:
    """Run (household, controller) jobs not yet in ``cache`` (one pickle each, so an interrupted sweep resumes), then
    gather every cached job of ``jobs``."""
    import pickle
    import sys
    from concurrent.futures import as_completed

    _open_cache(cache)

    def path_of(name, ctrl):
        return cache / f"{name}_{ctrl}.pkl"

    todo = [(n, inputs[n], c, pv_forecast, cfg) for n, c in jobs if not path_of(n, c).exists()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_job_h3, j) for j in todo]
        for k, fut in enumerate(as_completed(futures), 1):
            name, ctrl, out = fut.result()
            path_of(name, ctrl).write_bytes(pickle.dumps(out))
            print(f"h3 {k}/{len(todo)} {name} {ctrl}", file=sys.stderr, flush=True)
    runs, paths = [], []
    for n, c in jobs:
        r, p = pickle.loads(path_of(n, c).read_bytes())
        runs.extend(r if c == "C1" else [x for x in r if x["controller"] == c])
        paths.extend(p)
    return {"runs": pd.DataFrame(runs), "paths": pd.DataFrame(paths), "config": cfg}


def npv_terms(saving: dict[float, float], path: np.ndarray, cap: float, valuation: str, years: int,
              cfg: Config = Config(), residual: bool = False) -> tuple[float, float]:
    """NPV of capacity ``cap`` as A - c B (c = capex per kWh, before any subsidy) under one valuation.

    ``saving``: the household's yearly saving by capacity (0 included); ``path``: fade at ``H3_PATH_T``. A battery is
    replaced at ``cfg.replacement_share`` of its capex when its state of health falls below 1 - end_of_life_fade, and
    its fade path restarts; "none" ignores fade, "cost" charges replacement cost x mean yearly fade / end_of_life_fade.
    ``residual`` (valued and proportional only) credits the life left above the replacement threshold at the horizon,
    linearly at the replacement price, discounted (PLAN.md, "NPV with residual value, design").
    """
    from scipy.interpolate import PchipInterpolator

    r = cfg.discount_rate
    disc = 1.0 / (1.0 + r) ** np.arange(1, years + 1)
    s_k = saving[cap]
    if valuation == "none":
        return s_k * disc.sum(), cap
    if valuation == "cost":
        yearly = float(np.interp(years, H3_PATH_T, path)) / years
        return s_k * disc.sum(), cap * (1.0 + cfg.replacement_share * yearly / cfg.end_of_life_fade * disc.sum())
    ks = np.array(sorted(saving))
    curve = PchipInterpolator(ks, np.array([saving[k] for k in ks]))
    a, b, age = 0.0, cap, 0.0
    for y in range(1, years + 1):
        soh = 1.0 - float(np.interp(age + 0.5, H3_PATH_T, path))
        a += disc[y - 1] * (float(curve(cap * soh)) if valuation == "valued" else s_k * soh)
        age += 1.0
        if 1.0 - float(np.interp(age, H3_PATH_T, path)) < 1.0 - cfg.end_of_life_fade and y < years:
            b += cfg.replacement_share * cap * disc[y - 1]
            age = 0.0
    if residual:
        soh_end = 1.0 - float(np.interp(age, H3_PATH_T, path))
        left = max(soh_end - (1.0 - cfg.end_of_life_fade), 0.0) / cfg.end_of_life_fade
        b -= cfg.replacement_share * cap * left * disc[-1]
    return a, b


def h3_terms(runs: pd.DataFrame, paths: pd.DataFrame, cfg: Config = Config(), horizons=(YEARS, H3_YEARS),
             valuations=VALUATIONS, residual: bool = False):
    """A and B of ``npv_terms`` for every household, sizing, controller, ageing combination, capacity, valuation and
    horizon."""
    rows = []
    for (hh, z, ctrl), p in paths.groupby(["household", "pv_sizing", "controller"]):
        r = runs[(runs["household"] == hh) & (runs["pv_sizing"] == z)]
        saving = {0.0: 0.0, **{float(k): float(v) for k, v in
                              r[r["controller"] == ctrl].set_index("capacity_kwh")["saving_pln"].items()}}
        kwp = float(r["pv_kwp"].iloc[0])
        for _, q in p.iterrows():
            path = np.asarray(q["path"], dtype=float)
            for val in valuations:
                for years in horizons:
                    # horizons past YEARS credit the life left, else a battery replaced late is charged in full
                    # (review of 2026-12-11, Q21)
                    a, b = npv_terms(saving, path, float(q["capacity_kwh"]), val, years, cfg,
                                     residual=(residual or years > YEARS) and val in ("valued", "proportional"))
                    rows.append({"household": hh, "pv_sizing": z, "controller": ctrl, "model": q["model"],
                                 "scenario": q["scenario"], "valuation": val, "years": years,
                                 "capacity_kwh": float(q["capacity_kwh"]), "a": a, "b": b, "pv_kwp": kwp})
    return pd.DataFrame(rows)


GROUP = ["household", "pv_sizing", "controller", "model", "scenario", "valuation", "years"]


class NpvTable:
    """``h3_terms`` as arrays: NPV = A - c B (+ PME2) for each group (rows) and capacity (columns, 0 kWh first)."""

    def __init__(self, terms: pd.DataFrame):
        a = terms.pivot_table(index=GROUP, columns="capacity_kwh", values="a")
        b = terms.pivot_table(index=GROUP, columns="capacity_kwh", values="b").loc[a.index, a.columns]
        self.index = a.index.to_frame(index=False)
        self.caps = np.r_[0.0, a.columns.to_numpy(float)]
        self.a = np.c_[np.zeros(len(a)), a.to_numpy()]
        self.b = np.c_[np.zeros(len(a)), b.to_numpy()]
        self.kwp = terms.groupby(GROUP)["pv_kwp"].first().loc[a.index].to_numpy(float)

    def npv(self, price: float, pme2: bool = False) -> np.ndarray:
        v = self.a - price * self.b
        if pme2:
            v = v + np.array([[pme2_subsidy(price * k, k, kw) for k in self.caps] for kw in self.kwp])
        return v

    def optimum(self, price: float, pme2: bool = False) -> pd.DataFrame:
        """K* per group: the capacity with the highest NPV, ties to the smaller (0 kWh when nothing pays)."""
        v = self.npv(price, pme2)
        missing = np.isnan(v)  # second review, point 13: a capacity without a run is skipped, not chosen
        best = np.where(missing, -np.inf, v).argmax(axis=1)  # first maximum: capacities ascend, ties to the smaller
        none = missing.all(axis=1)
        return self.index.assign(price=price, pme2=pme2,
                                 k_opt=np.where(none, np.nan, self.caps[best].astype(float)),
                                 npv_opt=np.where(none, np.nan, v[np.arange(len(best)), best]))

    def break_even(self, pme2: bool = False, step: float = 10.0, top: float = 4000.0) -> pd.DataFrame:
        """The highest price on a ``step`` grid at which some capacity has positive NPV (0 if none). NPV falls with
        the price for every capacity (the subsidy's 30 % never outgrows the capex), so the paying prices are an
        interval from 0."""
        out = np.zeros(len(self.index))
        for p in np.arange(step, top + step / 2, step):
            out[self.npv(p, pme2)[:, 1:].max(axis=1) > 1e-9] = p
        return self.index.assign(pme2=pme2, break_even=out)


def h3_counts(opt: pd.DataFrame, valuation: str, against: str = "none") -> tuple[str, pd.DataFrame]:
    """The registered H3 count on one slice of ``NpvTable.optimum`` rows (one controller, sizing, ageing combination,
    horizon and subsidy): at each price, medians of K* and households whose K* moves down or up from ``against`` to
    ``valuation``. Verdict over the prices where the median K* under ``against`` is positive."""
    rows = []
    for price, g in opt.groupby("price"):
        k = g.pivot_table(index="household", columns="valuation", values="k_opt")
        diff = k[valuation] - k[against]
        rows.append({"price": price, f"K* {against}": k[against].median(), f"K* {valuation}": k[valuation].median(),
                     "down": int((diff < 0).sum()), "up": int((diff > 0).sum()), "same": int((diff == 0).sum())})
    t = pd.DataFrame(rows)
    live = t[t[f"K* {against}"] > 0]
    t = t.astype({"price": object, "down": object, "up": object, "same": object})  # keep integers in tables
    t["price"] = [f"{p:,.0f}" for p in t["price"]]
    if live.empty:
        verdict = "undecided (no price with a positive median K* without ageing)"
    elif (live["down"] > live["up"]).all():
        verdict = "supported"
    elif (live["up"] > live["down"]).all():
        verdict = "reversed"
    else:
        verdict = "not supported"
    return verdict, t


def summary_h3(res: dict, cfg: Config = Config()) -> str:
    runs, paths, sample = res["runs"], res["paths"], res["sample"]
    terms = h3_terms(runs, paths, cfg)
    tab = NpvTable(terms)
    opt = pd.concat([tab.optimum(p, s) for p in H3_PRICES for s in (False, True)], ignore_index=True)
    be = pd.concat([tab.break_even(s) for s in (False, True)], ignore_index=True)
    ctrls = [c for c in ("C1", "C3b") if c in set(paths["controller"])]

    def sl(frame, ctrl="C1", z=1.0, combo=HEADLINE, years=YEARS, pme2=False):
        f = frame[(frame["controller"] == ctrl) & (frame["pv_sizing"] == z) & (frame["model"] == combo[0])
                  & (frame["scenario"] == combo[1])]
        f = f[f["years"] == years] if "years" in f else f
        return f[f["pme2"] == pme2] if ("pme2" in f and pme2 is not None) else f

    n1 = runs.loc[runs["controller"] == "C1", "household"].nunique()
    n3 = runs.loc[runs["controller"] == "C3b", "household"].nunique()
    out = [f"""# H3: capacity sweep 0-20 kWh

Design registered in PLAN.md ("H3: capacity sweep, design") before the run. Test period {REPORT[0]} to {REPORT[1]},
median device, capacities 0-{max(H3_CAPACITIES):g} kWh at 0.5C; C1 on {n1} households, C3b on {n3} of the test
sample. NPV at {cfg.discount_rate:.0%}, capex proportional to capacity, replacement at {cfg.replacement_share:.0%} of
capex below {1 - cfg.end_of_life_fade:.0%} state of health. K* = the capacity with the highest NPV (0 when nothing
pays). Valuations: **none** (no fade),
**valued** (primary: year y earns the saving of the faded capacity, read from the household's own sweep),
**proportional** (saving x state of health), **cost** (saving less replacement cost x fade / 20 %).

## Verdict (C1, valued against none, headline ageing, {YEARS} years, without PME2)
"""]
    for z in cfg.pv_sizings:
        v, t = h3_counts(sl(opt, z=z), PRIMARY)
        out.append(f"\n**PV {z:g} kWp per MWh: H3 {v}.** Median K* (kWh) and households whose K* moves down or "
                   f"up, by price (PLN/kWh):\n\n" + _md(t, "{:g}"))
    rows = []
    variants = [(f"{val}, headline", dict(), val) for val in ("valued", "proportional", "cost")]
    variants += [(f"valued, {m} {s}", dict(combo=(m, s)), "valued") for m, s in ALL_COMBOS if (m, s) != HEADLINE]
    variants += [("valued, with PME2", dict(pme2=True), "valued"), (f"valued, {H3_YEARS} years", dict(years=H3_YEARS),
                                                                     "valued")]
    if "C3b" in ctrls:
        variants += [("C3b, valued, headline", dict(ctrl="C3b"), "valued"),
                     ("C3b, cost, headline", dict(ctrl="C3b"), "cost")]
    for label, kw, val in variants:
        row = {"variant": label}
        for z in cfg.pv_sizings:
            f = sl(opt, z=z, **kw)
            row[f"PV {z:g}"] = h3_counts(f, val)[0] if len(f) else "-"
        rows.append(row)
    out.append("\n### The same count for every variant (reported, not used for the verdict)\n\n" + _md(pd.DataFrame(rows))
               + "\n\"cost\" as built charges the capital twice (capex up front plus replacement cost x fade, no residual "
               "value), so it leans towards small batteries; found after the run (PLAN.md, \"H3: result\").\n")

    def kmed(ctrl, z, pme2):
        f = sl(opt, ctrl=ctrl, z=z, pme2=pme2)
        k = f.pivot_table(index="price", columns="valuation", values="k_opt", aggfunc="median")[list(VALUATIONS)]
        k.index = [f"{p:,.0f}" for p in k.index]
        return k.rename_axis("price")

    for ctrl in ctrls:
        for z in cfg.pv_sizings:
            r = runs[(runs["controller"].isin([ctrl, "C0"])) & (runs["pv_sizing"] == z)]
            if ctrl == "C3b":
                r = r[r["household"].isin(sample)]
            p = sl(paths, ctrl=ctrl, z=z)
            sw = r.groupby("capacity_kwh")[["saving_pln", "battery_export_kwh", "import_kwh", "standby_kwh"]].median()
            sw = sw.join(p.groupby("capacity_kwh")[["efc_per_year", "mean_soc", "fade_pp_per_year"]].median())
            for lab, val, s in (("NPV none", "none", False), ("NPV valued", "valued", False),
                                ("NPV valued + PME2", "valued", True)):
                n = tab.npv(cfg.central_capex_per_kwh, s)
                ix = tab.index
                m = ((ix["controller"] == ctrl) & (ix["pv_sizing"] == z) & (ix["model"] == HEADLINE[0])
                     & (ix["scenario"] == HEADLINE[1]) & (ix["years"] == YEARS) & (ix["valuation"] == val)).to_numpy()
                sw[f"{lab} @{cfg.central_capex_per_kwh:,.0f}"] = pd.Series(np.median(n[m], axis=0), index=tab.caps)
            b = sl(be, ctrl=ctrl, z=z, pme2=None).pivot_table(index="valuation", columns="pme2", values="break_even",
                                                   aggfunc="median").reindex(list(VALUATIONS))
            b.columns = ["without PME2" if not c else "with PME2" for c in b.columns]
            share = sl(opt, ctrl=ctrl, z=z, pme2=None)
            share = share[share["price"].between(*H3_MARKET)]
            pays = share.groupby(["valuation", "pme2"])["k_opt"].apply(lambda k: (k > 0).mean()).unstack()
            n_h = r.loc[r["controller"] == ctrl, "household"].nunique()
            out.append(f"""
## {ctrl}, PV {z:g} kWp per MWh ({n_h} households, medians; headline ageing, {YEARS} years)

{_md(sw.reset_index(), "{:,.2f}")}
K* by price (PLN/kWh), without PME2:

{_md(kmed(ctrl, z, False).reset_index(), "{:g}")}
K* by price, with PME2:

{_md(kmed(ctrl, z, True).reset_index(), "{:g}")}
Break-even price (highest price at which some capacity pays, PLN/kWh):

{_md(b.reset_index())}
Share of households for which some capacity pays at market prices ({H3_MARKET[0]:,.0f}-{H3_MARKET[1]:,.0f} PLN/kWh,
all price levels pooled): {', '.join(f'{v} {pays.loc[v, False]:.0%} ({pays.loc[v, True]:.0%} with PME2)'
                                     for v in VALUATIONS)}.
""")
    return "".join(out)


def write_h3(res: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["paths"].drop(columns="path").round(5).to_csv(out_dir / "ageing.csv", index=False)
    res["paths"].to_json(out_dir / "fade_paths.json", orient="records")
    (out_dir / "summary.md").write_text(summary_h3(res))


# --- Question 3: compression of the RCE spread (PLAN.md, "Spread compression, design") -------------------------------

SPREAD_FACTORS = (0.75, 0.50)  # the registered scenarios: spread scaled down by 25 % and 50 %
SPREAD_CAPACITIES = (2.5, 5.0, 7.5, 10.0)


def compress_spread(rce: pd.Series, factor: float) -> pd.Series:
    """Scale every quarter-hour's deviation from its local day's mean price by ``factor``: the daily mean stays, every
    intra-day difference (the evening-minus-midday spread among them) is multiplied by ``factor``."""
    day = rce.index.tz_convert(TZ).normalize()
    mean = rce.groupby(day).transform("mean")
    return mean + factor * (rce - mean)


def _cstar(d, battery, site, imp_p, lam_c1, tariff, rules, wear, month_of, cap_deficit: bool = True):
    """C* as in stage 1 (``cstar_plan``, starting from C1's ledger), executed on the median device."""
    plan, _ = cstar_plan(d, battery, site, imp_p, lam_c1, tariff, rules, wear, cap_deficit=cap_deficit)
    return execute(d, plan, battery, site, DEVICES[EVAL_DEVICE])


def run_household_spread(name: str, df: pd.DataFrame, pv_forecast, factor: float, capacities, with_c3b: bool,
                         cfg: Config = Config()):
    """One household with the RCE spread scaled by ``factor``, median device, both PV sizings: C0; C1 (and C3b) at
    each of ``capacities`` (0.5C); C* (headline wear) at 10 kWh. Fade paths under the three Naumann combinations."""
    from .mpc import c3_mpc

    df = df.assign(rce=compress_spread(df["rce"], factor)) if factor != 1.0 else df
    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    tariff = ImportTariff(energy_price=cfg.energy_price, distribution_variable=cfg.distribution)
    rules = NetBillingRules()
    imp_s = tariff.marginal_price(df.index)
    imp_p = imp_s.to_numpy(float)
    wear = cfg.wear_cost(HEADLINE)
    floor = "import"  # the step's import price (review of 2026-12-11, Q6)
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    runs, paths = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site = Site(export_cap_kw=kwp)
        base = {"household": name, "pv_sizing": sizing, "spread_factor": factor, "annual_mwh": annual_mwh,
                "pv_kwp": kwp}
        c0 = _score(d, no_battery(d, site), tariff, rules)
        c0.pop("_lambda_by_month")
        runs.append({**base, "controller": "C0", "capacity_kwh": 0.0, **c0, "saving_pln": 0.0})
        for cap in capacities:
            battery = make_battery(cap, H3_C_RATE * cap, kwp, cfg)
            flows = {"C1": greedy(d, battery, site, dev)}
            sc = _score(d, flows["C1"], tariff, rules)
            lam_c1 = sc.pop("_lambda_by_month").fillna(1.0)
            scores = {"C1": sc}
            if with_c3b:
                flows["C3b"] = c3_mpc(d, battery, site, dev, imp_p, causal_lambda(name, kwp, battery, spread=factor),
                                      wear, pv_forecast, kwp, export_floor=floor)
            if cap == 10.0:
                flows["Cstar_head"] = _cstar(d, battery, site, imp_s, lam_c1, tariff, rules, wear, d.index.month)
            for label in flows:
                if label != "C1":
                    scores[label] = _score(d, flows[label], tariff, rules)
                    scores[label].pop("_lambda_by_month")
                runs.append({**base, "controller": label, "capacity_kwh": cap, **scores[label],
                             "saving_pln": c0["cost_pln"] - scores[label]["cost_pln"]})
                soc0 = float(flows[label]["soc"].iloc[first - 1]) / cap if first > 0 else cfg.soc_min
                paths.extend({**base, "controller": label, "capacity_kwh": cap, **r}
                             for r in _fade_paths(flows[label], win, cap, soc0, NAUMANN_COMBOS))
    return runs, paths


def _job_spread(args):
    return args[0], args[3], run_household_spread(*args)  # (name, df, forecast, factor, ...)


def run_spread(inputs: dict[str, pd.DataFrame], pv_forecast, jobs: list[tuple[str, float, tuple, bool]], cache: Path,
               cfg: Config = Config(), workers: int = 2) -> dict:
    """Jobs (household, factor, capacities, with C3b), cached one pickle each as in ``run_h3``."""
    import pickle
    import sys
    from concurrent.futures import as_completed

    _open_cache(cache)

    def path_of(name, factor):
        return cache / f"{name}_{factor:.2f}.pkl"

    todo = [(n, inputs[n], pv_forecast, f, caps, c3, cfg) for n, f, caps, c3 in jobs if not path_of(n, f).exists()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_job_spread, j) for j in todo]
        for k, fut in enumerate(as_completed(futures), 1):
            name, factor, out = fut.result()
            path_of(name, factor).write_bytes(pickle.dumps(out))
            print(f"spread {k}/{len(todo)} {name} {factor}", file=sys.stderr, flush=True)
    runs, paths = [], []
    for n, f, _, _ in jobs:
        r, p = pickle.loads(path_of(n, f).read_bytes())
        runs.extend(r)
        paths.extend(p)
    return {"runs": pd.DataFrame(runs), "paths": pd.DataFrame(paths), "config": cfg}


def _net_at(runs: pd.DataFrame, paths: pd.DataFrame, cap: float, cfg: Config = Config()) -> pd.DataFrame:
    """Net value (saving less headline ageing cost, as for H1) per household, sizing, factor and controller at one
    capacity."""
    keys = ["household", "pv_sizing", "spread_factor", "controller"]
    p = paths[(paths["capacity_kwh"] == cap) & (paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])]
    r = runs[runs["capacity_kwh"] == cap]
    m = r[keys + ["saving_pln", "battery_export_kwh"]].merge(p[keys + ["fade_pp_per_year", "efc_per_year"]], on=keys)
    m["ageing_cost_pln"] = cap * cfg.replacement_cost_per_kwh * m["fade_pp_per_year"] / 100.0 / cfg.end_of_life_fade
    m["net_value_pln"] = m["saving_pln"] - m["ageing_cost_pln"]
    return m


def summary_spread(res: dict, cfg: Config = Config()) -> str:
    sample = res["sample"]
    caps = set(SPREAD_CAPACITIES)
    base = res["baseline"]
    b_runs = base["runs"][base["runs"]["household"].isin(sample) & base["runs"]["capacity_kwh"].isin(caps | {0.0})
                          & base["runs"]["controller"].isin(["C0", "C3b"])].assign(spread_factor=1.0)
    b_paths = base["paths"][base["paths"]["household"].isin(sample) & base["paths"]["capacity_kwh"].isin(caps)
                            & (base["paths"]["controller"] == "C3b")].assign(spread_factor=1.0)
    s_runs = res["runs"]
    c1_base = s_runs[(s_runs["spread_factor"] == 1.0) & (s_runs["controller"] == "C1")]
    c1_h3 = base["runs"][(base["runs"]["controller"] == "C1") & (base["runs"]["capacity_kwh"] == 10.0)
                         & base["runs"]["household"].isin(sample)]
    check = (c1_base.set_index(["household", "pv_sizing"])["saving_pln"]
             - c1_h3.set_index(["household", "pv_sizing"])["saving_pln"]).abs().max()
    # baseline C1 below 10 kWh comes from the H3 sweep (C1 at 10 kWh is rerun here, identical)
    b_c1 = base["runs"][base["runs"]["household"].isin(sample) & base["runs"]["capacity_kwh"].isin(caps - {10.0})
                        & (base["runs"]["controller"] == "C1")].assign(spread_factor=1.0)
    b_c1p = base["paths"][base["paths"]["household"].isin(sample) & base["paths"]["capacity_kwh"].isin(caps)
                          & (base["paths"]["controller"] == "C1")].assign(spread_factor=1.0)
    b_c1p = b_c1p[b_c1p["model"] == HEADLINE[0]]
    runs = pd.concat([s_runs, b_runs[b_runs["controller"] != "C0"], b_c1], ignore_index=True)
    paths = pd.concat([res["paths"][~((res["paths"]["spread_factor"] == 1.0) & (res["paths"]["controller"] == "C1"))],
                       b_paths, b_c1p], ignore_index=True)
    factors = sorted(runs["spread_factor"].unique(), reverse=True)
    net = _net_at(runs, paths, 10.0, cfg)
    out = [f"""# Question 3: compression of the RCE spread

Design registered in PLAN.md ("Spread compression (question 3), design") before the run. RCE' = daily mean + f x (RCE -
daily mean) per local day, f = 1 (as observed), 0.75 and 0.50; import tariff unchanged. {len(sample)} households of
the test sample, median device, {REPORT[0]} to {REPORT[1]}. Baseline C3b and C1 below 10 kWh from the H3 sweep; C1
at 10 kWh rerun here matches it to {check:.2f} PLN/yr.
"""]
    for z in cfg.pv_sizings:
        rows = []
        for f in factors:
            n = net[(net["pv_sizing"] == z) & (net["spread_factor"] == f)]
            piv = n.pivot_table(index="household", columns="controller", values="net_value_pln")
            sv = n.pivot_table(index="household", columns="controller", values="saving_pln").median()
            g3, gs = (piv["C3b"] - piv["C1"]).to_numpy(), (piv["Cstar_head"] - piv["C1"]).to_numpy()
            l3, h3_ = _boot_median(g3)
            ls, hs = _boot_median(gs)
            share = ((piv["C3b"] - piv["C1"]) / (piv["Cstar_head"] - piv["C1"])).median()
            ex = n[n["controller"] == "C3b"]["battery_export_kwh"].median()
            rows.append({"spread": f"{f:.0%}", "saving C1": f"{sv['C1']:,.0f}", "saving C3b": f"{sv['C3b']:,.0f}",
                         "saving C*": f"{sv['Cstar_head']:,.0f}",
                         "C3b - C1 net": f"{np.median(g3):,.0f} ({l3:,.0f} to {h3_:,.0f})",
                         "C* - C1 net": f"{np.median(gs):,.0f} ({ls:,.0f} to {hs:,.0f})",
                         "C3b share of C*'s gain": f"{share:.0%}", "C3b battery export, kWh": f"{ex:,.0f}"})
        out.append(f"""
## PV {z:g} kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

{_md(pd.DataFrame(rows))}""")
    p_head = paths[(paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])
                   & paths["controller"].isin(["C1", "C3b"])]
    rows = []
    for f in factors:
        rr, pp = runs[runs["spread_factor"] == f], p_head[p_head["spread_factor"] == f]
        c0 = rr[rr["controller"] == "C0"]
        if c0.empty:
            c0 = s_runs[(s_runs["spread_factor"] == 1.0) & (s_runs["controller"] == "C0")]
        terms = h3_terms(pd.concat([rr[rr["controller"].isin(["C1", "C3b"])], c0]), pp.drop(columns="spread_factor"),
                         cfg, horizons=(YEARS,))
        tab = NpvTable(terms)
        for pme2 in (False, True):
            be = tab.break_even(pme2)
            be = be[be["valuation"].isin(["none", PRIMARY])]
            med = be.groupby(["controller", "pv_sizing", "valuation"])["break_even"].median()
            pays = pd.concat([tab.optimum(p, pme2) for p in H3_PRICES if H3_MARKET[0] <= p <= H3_MARKET[1]])
            pays = pays[pays["valuation"] == PRIMARY]
            for ctrl in ("C1", "C3b"):
                for z in cfg.pv_sizings:
                    any_pays = (pays[(pays["controller"] == ctrl) & (pays["pv_sizing"] == z)]["k_opt"] > 0).mean()
                    rows.append({"_f": f, "spread": f"{f:.0%}", "PME2": "yes" if pme2 else "no", "controller": ctrl,
                                 "PV": f"{z:g}", "break-even, fade valued": f"{med[(ctrl, z, PRIMARY)]:,.0f}",
                                 "break-even, no fade": f"{med[(ctrl, z, 'none')]:,.0f}",
                                 "pays at 1 500-3 000": f"{any_pays:.0%}"})
    t = pd.DataFrame(rows).sort_values(["PME2", "controller", "PV", "_f"], ascending=[True, True, True, False])
    t = t.drop(columns="_f")
    out.append(f"""
## Break-even battery price (PLN/kWh installed, median over households; capacities 2.5-10 kWh, 10 years)

{_md(t)}""")
    return "".join(out)


def write_spread(res: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["paths"].drop(columns="path").round(5).to_csv(out_dir / "ageing.csv", index=False)
    (out_dir / "summary.md").write_text(summary_spread(res))


# --- Import tariffs G12 and dynamic (PLAN.md, "Import tariffs G12 and dynamic, design") -----------------------------

TARIFFS = ("G12", "dynamic")


def make_tariff(name: str, rce: pd.Series) -> ImportTariff:
    """"G11", "G12" (mean rates), "dynamic"; per operator "G11@PGE", "G12@PGE"; layout tests on mean rates
    "G12@mean+pge" (PGE's seasonal layout) and "G12@mean+winter" (standard layout on winter-time clocks)."""
    from .tariffs import tariff_dynamic, tariff_g11, tariff_g11_operator, tariff_g12, tariff_g12_operator

    if "@" in name:
        group, spec = name.split("@")
        if group == "G11":
            return tariff_g11_operator(spec)
        if spec == "mean+pge":
            return tariff_g12_operator(rce.index, None, layout="pge")
        if spec == "mean+winter":
            return tariff_g12_operator(rce.index, None, clock="winter")
        return tariff_g12_operator(rce.index, spec)
    return {"G11": lambda: tariff_g11(), "G12": lambda: tariff_g12(rce.index),
            "dynamic": lambda: tariff_dynamic(rce)}[name]()


def run_household_tariff(name: str, df: pd.DataFrame, pv_forecast, tariff_name: str, cfg: Config = Config(),
                         wear: float | None = None, only: tuple | None = None):
    """One household under one import tariff, 10 kWh / 5 kW, median device, both PV sizings: C0, C1, C3b, C3b-g (grid
    charging, no battery export), C* and C*-g. Fade paths under the Naumann combinations. ``wear`` overrides the
    headline wear cost the planners use; ``only`` limits the controllers run besides C0 and C1 (it may also name
    "C1d", which is not run otherwise)."""
    from .mpc import DynamicImport, c1_delayed, c3_mpc
    from .tariffs import DYNAMIC_ADDER, VAT

    tariff = make_tariff(tariff_name, df["rce"])
    rules = NetBillingRules()
    imp_s = tariff.marginal_price(df.index)
    imp_p = imp_s.to_numpy(float)
    hour = (df.index.tz_convert("UTC").floor("h").as_unit("ns").asi8 // 3_600_000_000_000).astype(np.int64)
    dyn = (DynamicImport(tariff.distribution_series(df.index).to_numpy(float), DYNAMIC_ADDER, VAT, hour=hour)
           if tariff_name == "dynamic" else None)
    wear = cfg.wear_cost(HEADLINE) if wear is None else wear
    wanted = set(only) if only is not None else {"C3b", "C3b-g", "Cstar_head", "Cstar-g"}
    annual_mwh = float(df.loc[_window(df.index), "load_kwh"].sum()) / 1000.0
    win = _window(df.index)
    first = int(np.argmax(win))
    dev = DEVICES[EVAL_DEVICE]
    runs, paths = [], []
    for sizing in cfg.pv_sizings:
        kwp = round(sizing * annual_mwh, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        site, site_g = Site(export_cap_kw=kwp), Site(export_cap_kw=kwp, allow_grid_charging=True)
        battery = make_battery(cfg.battery_kwh, cfg.battery_kw, kwp, cfg)
        base = {"household": name, "pv_sizing": sizing, "tariff": tariff_name, "annual_mwh": annual_mwh,
                "pv_kwp": kwp, "battery_kw": battery.power_kw}
        c0 = _score(d, no_battery(d, site), tariff, rules)
        c0.pop("_lambda_by_month")
        runs.append({**base, "controller": "C0", "capacity_kwh": 0.0, **c0, "saving_pln": 0.0, "grid_charge_kwh": 0.0})
        flows = {"C1": greedy(d, battery, site, dev)}
        sc1 = _score(d, flows["C1"], tariff, rules)
        lam_c1 = sc1.pop("_lambda_by_month").fillna(1.0)
        scores = {"C1": sc1}
        if wanted & {"C3b", "C3b-g"}:
            lam_dev = causal_lambda(name, kwp, battery, tariff_name)  # development year (review of 2026-12-11, Q13)
        if "C3b" in wanted:
            flows["C3b"] = c3_mpc(d, battery, site, dev, imp_p, lam_dev, wear, pv_forecast, kwp,
                                  export_floor="import", import_from_price=dyn)
        if "C3b-g" in wanted:
            flows["C3b-g"] = c3_mpc(d, battery, site_g, dev, imp_p, lam_dev, wear, pv_forecast, kwp,
                                    export_floor=np.inf, import_from_price=dyn)
        if "C1d" in wanted:
            flows["C1d"] = c1_delayed(d, battery, site, dev, pv_forecast, kwp)
        for label, s_, exp in (("Cstar_head", site, True), ("Cstar-g", site_g, False)):
            if label in wanted:
                flows[label] = _cstar_tariff(d, battery, s_, imp_s, lam_c1, tariff, rules, wear, exp)
        for label in flows:
            if label != "C1":
                scores[label] = _score(d, flows[label], tariff, rules)
                scores[label].pop("_lambda_by_month")
            runs.append({**base, "controller": label, "capacity_kwh": cfg.battery_kwh, **scores[label],
                         "saving_pln": c0["cost_pln"] - scores[label]["cost_pln"],
                         "grid_charge_kwh": float(flows[label].loc[win, "grid_ch"].sum())})
            soc0 = float(flows[label]["soc"].iloc[first - 1]) / cfg.battery_kwh if first > 0 else cfg.soc_min
            paths.extend({**base, "controller": label, "capacity_kwh": cfg.battery_kwh, **r}
                         for r in _fade_paths(flows[label], win, cfg.battery_kwh, soc0, NAUMANN_COMBOS))
    return runs, paths


def _cstar_tariff(d, battery, site, imp_s, lam_c1, tariff, rules, wear, battery_export):
    """C* under a tariff: as in stage 1 (``cstar_plan``, starting from C1's ledger), executed on the median device."""
    plan, _ = cstar_plan(d, battery, site, imp_s, lam_c1, tariff, rules, wear, battery_export=battery_export)
    return execute(d, plan, battery, site, DEVICES[EVAL_DEVICE])


def _job_tariff(args):
    return args[0], args[3], run_household_tariff(*args)  # (name, df, forecast, tariff, cfg, wear, only)


def run_tariffs(inputs: dict[str, pd.DataFrame], pv_forecast, jobs: list[tuple[str, str]], cache: Path,
                cfg: Config = Config(), workers: int = 2, wear: float | None = None,
                only: dict | None = None) -> dict:
    """Jobs (household, tariff), cached one pickle each as in ``run_h3``; ``only`` maps a tariff to its controllers."""
    import pickle
    import sys
    from concurrent.futures import as_completed

    _open_cache(cache)

    def path_of(name, tariff):
        return cache / f"{name}_{tariff}.pkl"

    todo = [(n, inputs[n], pv_forecast, t, cfg, wear, (only or {}).get(t)) for n, t in jobs
            if not path_of(n, t).exists()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_job_tariff, j) for j in todo]
        for k, fut in enumerate(as_completed(futures), 1):
            name, tariff, out = fut.result()
            path_of(name, tariff).write_bytes(pickle.dumps(out))
            print(f"tariff {k}/{len(todo)} {name} {tariff}", file=sys.stderr, flush=True)
    runs, paths = [], []
    for n, t in jobs:
        r, p = pickle.loads(path_of(n, t).read_bytes())
        runs.extend(r)
        paths.extend(p)
    return {"runs": pd.DataFrame(runs), "paths": pd.DataFrame(paths), "config": cfg}


CAUSAL = ("C1", "C3b", "C3b-g")


def _tariff_frames(res: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """All runs and fade paths at 10 kWh with a ``tariff`` column; G11 from the H3 sweep (C3b, and C1d when loaded)
    and the spread baseline."""
    sample = res["sample"]
    h3, sp = res["h3"], res["spread"]
    keep = sp["runs"]["household"].isin(sample) & (sp["runs"]["spread_factor"] == 1.0)
    g11_runs = pd.concat([
        sp["runs"][keep & sp["runs"]["controller"].isin(["C0", "C1", "Cstar_head"])],
        h3["runs"][h3["runs"]["household"].isin(sample) & h3["runs"]["controller"].isin(["C3b", "C1d"])
                   & (h3["runs"]["capacity_kwh"] == 10.0)]]).assign(tariff="G11")
    p_sp = sp["paths"][sp["paths"]["household"].isin(sample) & (sp["paths"]["spread_factor"] == 1.0)
                       & sp["paths"]["controller"].isin(["C1", "Cstar_head"])]
    p_h3 = h3["paths"][h3["paths"]["household"].isin(sample) & h3["paths"]["controller"].isin(["C3b", "C1d"])
                       & (h3["paths"]["capacity_kwh"] == 10.0)]
    g11_paths = pd.concat([p_sp, p_h3]).assign(tariff="G11")
    runs = pd.concat([g11_runs, res["runs"]], ignore_index=True)
    paths = pd.concat([g11_paths, res["paths"]], ignore_index=True)
    paths = paths[(paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])]
    return runs.drop(columns=["spread_factor"], errors="ignore"), paths.drop(columns=["spread_factor"], errors="ignore")


def summary_tariffs(res: dict, cfg: Config = Config(), causal: tuple = CAUSAL,
                    order: tuple = ("C0", "C1", "C3b", "C3b-g", "Cstar_head", "Cstar-g")) -> str:
    runs, paths = _tariff_frames(res)
    keys = ["household", "pv_sizing", "tariff", "controller"]
    m = runs.merge(paths[keys + ["fade_pp_per_year", "efc_per_year", "path"]], on=keys, how="left")
    m["ageing_cost_pln"] = (cfg.battery_kwh * cfg.replacement_cost_per_kwh * m["fade_pp_per_year"].fillna(0.0) / 100.0
                            / cfg.end_of_life_fade)
    c0 = m[m["controller"] == "C0"].pivot_table(index=["household", "pv_sizing"], columns="tariff", values="cost_pln")
    best_c0 = c0.min(axis=1).rename("best_c0")
    m = m.join(best_c0, on=["household", "pv_sizing"])
    m["gain_vs_best"] = m["best_c0"] - m["cost_pln"]
    m["net_vs_best"] = m["gain_vs_best"] - m["ageing_cost_pln"]
    tariffs = ["G11", *[t for t in TARIFFS if t in set(runs["tariff"])]]
    out = ["""# Import tariffs: G11, G12 and dynamic (2026 rates)

Design registered in PLAN.md ("Import tariffs G12 and dynamic, design") before the run. 25 households of the test
sample, 10 kWh / 5 kW, median device, headline ageing. G12: night zone 13-15 and 22-6, energy 0.7027 / 0.4665 and
distribution 0.4476 / 0.1425 PLN/kWh (day / night). Dynamic: (hourly day-ahead price + 0.087) x 1.23 with G12
distribution. C3b-g and C*-g may charge from the grid and may not export from the battery. "vs cheapest" compares
with the household's cheapest tariff without a battery, the battery's own value.
"""]
    for z in cfg.pv_sizings:
        mz = m[m["pv_sizing"] == z]
        cz = c0.xs(z, level="pv_sizing")
        cheapest = cz.idxmin(axis=1).value_counts(normalize=True).reindex(tariffs).fillna(0.0)
        nob = pd.DataFrame({"bill, median": cz.median().reindex(tariffs).map("{:,.0f}".format),
                            "cheapest for": cheapest.map("{:.0%}".format)}).rename_axis("tariff").reset_index()
        rows = []
        for t in tariffs:
            for c in order:
                g = mz[(mz["tariff"] == t) & (mz["controller"] == c)]
                if g.empty:
                    continue
                rows.append({"tariff": t, "controller": c, "bill": f"{g['cost_pln'].median():,.0f}",
                             "saving, same tariff": f"{g['saving_pln'].median():,.0f}",
                             "vs cheapest": f"{g['gain_vs_best'].median():,.0f}",
                             "vs cheapest, net of ageing": f"{g['net_vs_best'].median():,.0f}" if c != "C0" else "-",
                             "battery export, kWh": f"{g['battery_export_kwh'].median():,.0f}",
                             "grid charging, kWh": f"{g['grid_charge_kwh'].fillna(0).median():,.0f}",
                             "cycles": f"{g['efc_per_year'].median():,.0f}" if c != "C0" else "-"})
        caus = mz[mz["controller"].isin(causal)]
        best = caus.loc[caus.groupby("household")["net_vs_best"].idxmax()]
        combo = (best["tariff"] + " " + best["controller"]).value_counts(normalize=True)
        # break-even of 10 kWh for each tariff's best causal controller (median household), fade proportional
        trows = []
        for t in tariffs:
            g = caus[caus["tariff"] == t]
            pick = g.groupby("controller")["net_vs_best"].median().idxmax()
            gg = g[g["controller"] == pick]
            terms = []
            for _, r in gg.iterrows():
                a, b = npv_terms({0.0: 0.0, cfg.battery_kwh: r["gain_vs_best"]}, np.asarray(r["path"], dtype=float),
                                 cfg.battery_kwh, "proportional", YEARS, cfg)
                terms.append({"household": r["household"], "pv_sizing": z, "controller": pick, "model": HEADLINE[0],
                              "scenario": HEADLINE[1], "valuation": "proportional", "years": YEARS,
                              "capacity_kwh": cfg.battery_kwh, "a": a, "b": b, "pv_kwp": r["pv_kwp"]})
            tab = NpvTable(pd.DataFrame(terms))
            trows.append({"tariff": t, "best causal controller": pick,
                          "net gain vs cheapest, median": f"{gg['net_vs_best'].median():,.0f}",
                          "break-even, PLN/kWh": f"{tab.break_even(False)['break_even'].median():,.0f}",
                          "with PME2": f"{tab.break_even(True)['break_even'].median():,.0f}"})
        out.append(f"""
## PV {z:g} kWp per MWh

Without a battery (PLN/yr):

{_md(nob)}
With a 10 kWh battery (PLN/yr, medians over households):

{_md(pd.DataFrame(rows))}
Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): {', '.join(f'{k} {v:.0%}' for k, v in combo.items())}; median net gain of that best option
{best['net_vs_best'].median():,.0f} PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

{_md(pd.DataFrame(trows))}""")
    return "".join(out)


def write_tariffs(res: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["runs"].round(4).to_csv(out_dir / "runs.csv", index=False)
    res["paths"].drop(columns="path").round(5).to_csv(out_dir / "ageing.csv", index=False)
    (out_dir / "summary.md").write_text(summary_tariffs(res))


# --- Cost scenarios (PLAN.md, "Cost scenarios, design") ----------------------------------------------------------------

COST_SCENARIOS = {"low": (2000.0, 700.0), "median": (8000.0, 1400.0), "high": (8000.0, 2400.0)}  # (F, v), gross PLN


@dataclass(frozen=True)
class Finance:
    rate: float = 0.05
    years: int = 10
    threshold: float = 0.80  # replace the battery below this state of health
    decline: float = 0.03  # real fall of the battery price per year (replacement and residual value)
    residual: bool = False  # credit the battery's remaining usable life at the horizon


FINANCE_VARIANTS = {"central": Finance(), "discount 3 %": Finance(rate=0.03), "discount 8 %": Finance(rate=0.08),
                    "15 years": Finance(years=15, residual=True), "replacement at 70 %": Finance(threshold=0.70),
                    "price decline 0 %": Finance(decline=0.0), "price decline 6 %": Finance(decline=0.06),
                    "residual value": Finance(residual=True)}


def fade_schedule(path: np.ndarray, fin: Finance) -> tuple[np.ndarray, list[int], float]:
    """State of health in the middle of each year, the years at whose end the battery is replaced, and the state of
    health at the horizon. ``path``: fade at ``H3_PATH_T``; a replaced battery restarts on it."""
    age, mid, repl = 0.0, [], []
    for y in range(1, fin.years + 1):
        mid.append(1.0 - float(np.interp(age + 0.5, H3_PATH_T, path)))
        age += 1.0
        if 1.0 - float(np.interp(age, H3_PATH_T, path)) < fin.threshold and y < fin.years:
            repl.append(y)
            age = 0.0
    return np.array(mid), repl, 1.0 - float(np.interp(age, H3_PATH_T, path))


def cost_terms(saving: dict[float, float], path: np.ndarray, cap: float, valuation: str, fin: Finance) -> dict:
    """NPV parts that do not depend on the cost scenario: discounted benefits ``a``; and, per PLN/kWh of battery
    price v, the discounted replacements less the residual value, ``b`` (so NPV = a - F - v (cap + b) + subsidy)."""
    from scipy.interpolate import PchipInterpolator

    mid, repl, soh_end = fade_schedule(path, fin)
    disc = 1.0 / (1.0 + fin.rate) ** np.arange(1, fin.years + 1)
    if valuation == "valued":
        ks = np.array(sorted(saving))
        yearly = PchipInterpolator(ks, np.array([saving[k] for k in ks]))(cap * mid)
    elif valuation == "proportional":
        yearly = saving[cap] * mid
    else:
        raise ValueError(valuation)
    a = float((yearly * disc).sum())
    b = sum(cap * (1.0 - fin.decline) ** y * disc[y - 1] for y in repl)
    if fin.residual:
        left = max(soh_end - fin.threshold, 0.0) / (1.0 - fin.threshold)
        b -= cap * (1.0 - fin.decline) ** fin.years * left * disc[-1]
    return {"a": a, "b": float(b)}


def npv_cost(a: float, b: float, cap: float, fixed: float, per_kwh: float, pme2: bool, kwp: float) -> float:
    if cap <= 0:
        return 0.0
    capex = fixed + per_kwh * cap
    return a - capex - per_kwh * b + (pme2_subsidy(capex, cap, kwp) if pme2 else 0.0)


def break_even_per_kwh(a: float, b: float, cap: float, fixed: float, pme2: bool, kwp: float,
                       top: float = 6000.0) -> float:
    """The battery price v at which ``npv_cost`` is zero, for a given fixed cost (0 if it never pays). NPV falls with
    v, so bisection."""
    if npv_cost(a, b, cap, fixed, 0.0, pme2, kwp) <= 0:
        return 0.0
    lo, hi = 0.0, top
    if npv_cost(a, b, cap, fixed, hi, pme2, kwp) > 0:
        return hi
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if npv_cost(a, b, cap, fixed, mid, pme2, kwp) > 0 else (lo, mid)
    return lo


def _sweep_terms(runs: pd.DataFrame, paths: pd.DataFrame, ctrl: str, fin: Finance) -> pd.DataFrame:
    """``cost_terms`` for every household, sizing and capacity of an H3 sweep (headline ageing, fade valued)."""
    p = paths[(paths["controller"] == ctrl) & (paths["model"] == HEADLINE[0]) & (paths["scenario"] == HEADLINE[1])]
    rows = []
    for (hh, z), g in p.groupby(["household", "pv_sizing"]):
        r = runs[(runs["household"] == hh) & (runs["pv_sizing"] == z) & (runs["controller"] == ctrl)]
        saving = {0.0: 0.0, **{float(k): float(v) for k, v in r.set_index("capacity_kwh")["saving_pln"].items()}}
        for _, q in g.iterrows():
            t = cost_terms(saving, np.asarray(q["path"], dtype=float), float(q["capacity_kwh"]), "valued", fin)
            rows.append({"household": hh, "pv_sizing": z, "pv_kwp": float(r["pv_kwp"].iloc[0]),
                         "capacity_kwh": float(q["capacity_kwh"]), **t})
    return pd.DataFrame(rows)


def _point_terms(frame: pd.DataFrame, fin: Finance, cap: float = 10.0) -> pd.DataFrame:
    """``cost_terms`` at one capacity from rows with ``gain`` (saving against the reference) and ``path``."""
    rows = []
    for _, r in frame.iterrows():
        t = cost_terms({0.0: 0.0, cap: float(r["gain"])}, np.asarray(r["path"], dtype=float), cap, "proportional", fin)
        rows.append({"household": r["household"], "pv_sizing": r["pv_sizing"], "pv_kwp": r["pv_kwp"],
                     "capacity_kwh": cap, **t})
    return pd.DataFrame(rows)


def _best(terms: pd.DataFrame, fixed: float, per_kwh: float, pme2: bool) -> pd.DataFrame:
    """Each household's best capacity (0 included, ties to the smaller) and its NPV."""
    t = terms.assign(npv=[npv_cost(a, b, k, fixed, per_kwh, pme2, kw)
                          for a, b, k, kw in zip(terms["a"], terms["b"], terms["capacity_kwh"], terms["pv_kwp"])])
    zero = t.groupby(["household", "pv_sizing"]).head(1).assign(capacity_kwh=0.0, npv=0.0)
    t = pd.concat([zero, t]).sort_values(["household", "pv_sizing", "npv", "capacity_kwh"],
                                         ascending=[True, True, False, True])
    return t.groupby(["household", "pv_sizing"]).head(1)


def _ten_kwh_options(tariff_res: dict, low_wear: dict, extra: tuple = ()) -> pd.DataFrame:
    """10 kWh options on the test sample with their gain against the household's cheapest no-battery tariff and their
    headline fade path: C1 and C3b on G11, C3b-g on G12, and the low-wear reruns of C3b (G11) and C3b-g (G12)."""
    runs, paths = _tariff_frames(tariff_res)
    keys = ["household", "pv_sizing", "tariff", "controller"]
    c0 = runs[runs["controller"] == "C0"].pivot_table(index=["household", "pv_sizing"], columns="tariff",
                                                       values="cost_pln").min(axis=1).rename("best_c0")
    lw_paths = low_wear["paths"]
    lw_paths = lw_paths[(lw_paths["model"] == HEADLINE[0]) & (lw_paths["scenario"] == HEADLINE[1])]
    parts = []
    for frame, pth, sel, tag in ((runs, paths, [("G11", "C1"), ("G11", "C3b"), ("G12", "C3b-g"), *extra], ""),
                                 (low_wear["runs"], lw_paths, [("G11", "C3b"), ("G12", "C3b-g")], ", low wear")):
        m = frame.merge(pth[keys + ["path"]], on=keys)
        for t, c in sel:
            g = m[(m["tariff"] == t) & (m["controller"] == c)].join(c0, on=["household", "pv_sizing"])
            parts.append(g.assign(option=f"{c} {t}{tag}", gain=g["best_c0"] - g["cost_pln"]))
    return pd.concat(parts, ignore_index=True)[["household", "pv_sizing", "pv_kwp", "option", "gain", "path"]]


def summary_costs(h3: dict, tariff_res: dict, low_wear: dict, cfg: Config = Config(),
                  sweep_controllers: tuple = ("C1", "C3b"), extra: tuple = ()) -> str:
    ten = _ten_kwh_options(tariff_res, low_wear, extra)
    out = ["""# Cost scenarios

Design registered in PLAN.md ("Cost scenarios, design") before the run. Installed cost F + v K (gross PLN): low F 2 000,
v 700; median F 8 000, v 1 400; high F 8 000, v 2 400 (10 kWh: 9 000 / 22 000 / 32 000). Central finance: 5 % real,
10 years, battery replaced below 80 % state of health at v falling 3 % a year, no residual value (the 15-year variant
credits it). PME2: 30 % of cost, at most 800 PLN/kWh and 16 000 PLN, only from 10 kWh and 2 kWh per kWp.
Headline ageing. NPV medians over households (PLN); "pays" = share of households with a positive NPV.
"""]
    fin = FINANCE_VARIANTS["central"]
    # 1. Best capacity on the G11 sweeps, against no battery on G11 (fade valued)
    rows = []
    for ctrl in sweep_controllers:
        terms = _sweep_terms(h3["runs"], h3["paths"], ctrl, fin)
        for name, (fx, v) in COST_SCENARIOS.items():
            for pme2 in (False, True):
                b = _best(terms, fx, v, pme2)
                for z in cfg.pv_sizings:
                    bz = b[b["pv_sizing"] == z]
                    pos = bz[bz["capacity_kwh"] > 0]
                    rows.append({"controller": ctrl, "PV": f"{z:g}", "cost": name, "PME2": "yes" if pme2 else "no",
                                 "households": bz["household"].nunique(), "NPV at K*": f"{bz['npv'].median():,.0f}",
                                 "any battery pays": f"{(bz['capacity_kwh'] > 0).mean():.0%}",
                                 "K* when it pays": f"{pos['capacity_kwh'].median():g}" if len(pos) else "-"})
    out.append("\n## Best capacity, G11, against no battery on G11 (H3 sweeps, fade valued)\n\n"
               + _md(pd.DataFrame(rows)))
    # 2. 10 kWh options against the cheapest no-battery tariff
    terms = _point_terms(ten, fin).assign(option=ten["option"].to_numpy())
    rows = []
    for opt, g in terms.groupby("option", sort=False):
        for z in cfg.pv_sizings:
            gz = g[g["pv_sizing"] == z]
            row = {"option": opt, "PV": f"{z:g}"}
            for name, (fx, v) in COST_SCENARIOS.items():
                for pme2 in (False, True):
                    n = np.array([npv_cost(a, b, 10.0, fx, v, pme2, k) for a, b, k in zip(gz["a"], gz["b"], gz["pv_kwp"])])
                    row[f"{name}{' +PME2' if pme2 else ''}"] = f"{np.median(n):,.0f} ({(n > 0).mean():.0%})"
            rows.append(row)
    out.append("\n\n## 10 kWh on the test sample, against the cheapest tariff without a battery (fade proportional)\n\n"
               "Median NPV (share of households for which it pays):\n\n" + _md(pd.DataFrame(rows)))
    # 3. H5 under the new cost model: C1, G11, 10 kWh, against no battery on G11, median scenario, no subsidy
    c1 = _sweep_terms(h3["runs"], h3["paths"], "C1", fin)
    c1 = c1[c1["capacity_kwh"] == 10.0]
    h5 = {z: np.median([npv_cost(a, b, 10.0, *COST_SCENARIOS["median"], False, 0.0)
                        for a, b in zip(c1[c1["pv_sizing"] == z]["a"], c1[c1["pv_sizing"] == z]["b"])])
          for z in cfg.pv_sizings}
    out.append("\n\n**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV "
               + ", ".join(f"PV {z:g}: {v:,.0f} PLN" for z, v in h5.items())
               + f" - {'negative, H5 holds' if max(h5.values()) < 0 else 'not negative everywhere'}.\n")
    # 4. Tornado around the median scenario, 10 kWh
    rows = []
    for vname, f in FINANCE_VARIANTS.items():
        tv = _point_terms(ten, f).assign(option=ten["option"].to_numpy())
        for opt in ("C1 G11", "C3b-g G12"):
            for z in cfg.pv_sizings:
                g = tv[(tv["option"] == opt) & (tv["pv_sizing"] == z)]
                row = {"variant": vname, "option": opt, "PV": f"{z:g}"}
                for pme2 in (False, True):
                    n = [npv_cost(a, b, 10.0, *COST_SCENARIOS["median"], pme2, k) for a, b, k in zip(g["a"], g["b"], g["pv_kwp"])]
                    row["median cost" + (" +PME2" if pme2 else "")] = f"{np.median(n):,.0f}"
                n = [npv_cost(a, b, 10.0, *COST_SCENARIOS["low"], True, k) for a, b, k in zip(g["a"], g["b"], g["pv_kwp"])]
                row["low cost +PME2"] = f"{np.median(n):,.0f}"
                rows.append(row)
    out.append("\n## Finance sensitivities, 10 kWh (median NPV, PLN)\n\n" + _md(pd.DataFrame(rows)))
    # 5. Break-even battery price per kWh given the fixed part
    rows = []
    for opt, g in terms.groupby("option", sort=False):
        for z in cfg.pv_sizings:
            gz = g[g["pv_sizing"] == z]
            row = {"option": opt, "PV": f"{z:g}"}
            for fx in (2000.0, 8000.0):
                for pme2 in (False, True):
                    v = [break_even_per_kwh(a, b, 10.0, fx, pme2, k) for a, b, k in zip(gz["a"], gz["b"], gz["pv_kwp"])]
                    row[f"F {fx:,.0f}{' +PME2' if pme2 else ''}"] = f"{np.median(v):,.0f}"
            rows.append(row)
    out.append("\n## Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)\n\n"
               + _md(pd.DataFrame(rows)))
    return "".join(out)


def write_costs(h3: dict, tariff_res: dict, low_wear: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    low_wear["runs"].round(4).to_csv(out_dir / "low_wear_runs.csv", index=False)
    low_wear["paths"].drop(columns="path").round(5).to_csv(out_dir / "low_wear_ageing.csv", index=False)
    (out_dir / "summary.md").write_text(summary_costs(h3, tariff_res, low_wear))
