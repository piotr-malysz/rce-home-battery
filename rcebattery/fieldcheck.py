"""Field check of the ageing model against home storage in operation (PLAN.md, "Checks").

Question: run as plain PV self-consumption storage (controller C1), do the BLAST-Lite LFP cell models age a home
battery as fast as home batteries age in the field? Benchmarks registered in PLAN.md: roughly 200 equivalent full
cycles a year, and 2-3 points of usable capacity a year (Figgener et al. 2024, Nature Energy 9, 1438-1447: 21 German
systems measured for up to eight years, 2015-2022).

Setup:
- load: the 74 HTW Berlin household profiles (2010, 1-minute, summed over phases, 15-minute energy);
- PV: PVGIS-SARAH3 for Warsaw (52.23 N, 21.01 E), 2010, 35 deg south, 14 % losses, scaled per household;
- sizing: PV kWp = 1.5 x annual MWh, battery kWh = PV kWp, power 0.5 C, SoC 5-100 %, export cap = PV kWp;
- ageing: the year's SoC path repeated for ``years`` at a constant cell temperature (20 C central).

Outputs (``results/fieldcheck``): per-household statistics and fade, the field scalar fitted to 2.0/2.5/3.0 points
a year on the median household, a temperature sweep, the cycle fade per EFC that sets the optimiser's wear cost,
and ``summary.md``. The load profiles themselves are not written out.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from . import STEP_HOURS
from .ageing import BLAST_MODELS, SCALAR_SCENARIOS, blast_life, life_at, wear_cost_per_kwh
from .controllers import Battery, Site, greedy

FIGGENER_PP_PER_YEAR = (2.0, 2.5, 3.0)  # low, central, high
CALIBRATION_YEARS = 8  # the longest records in Figgener et al.
CENTRAL_TEMPERATURE_C = 20.0


@dataclass(frozen=True)
class Sizing:
    kwp_per_mwh: float = 1.5
    kwh_per_kwp: float = 1.0
    c_rate: float = 0.5
    soc_min: float = 0.05


def household_path(load_kwh: pd.Series, pv_kwh_per_kwp: pd.Series, sizing: Sizing = Sizing()) -> tuple[np.ndarray,
                                                                                                         dict]:
    """C1 on one household; returns the SoC path (fraction, one value per step boundary) and operating statistics.

    ``load_kwh`` should cover one year: cycle counts are reported per path as ``efc_per_year``.
    """
    annual_mwh = float(load_kwh.sum()) / 1000.0
    kwp = round(sizing.kwp_per_mwh * annual_mwh, 1)
    cap = kwp * sizing.kwh_per_kwp
    df = pd.DataFrame({"pv_kwh": pv_kwh_per_kwp.to_numpy() * kwp, "load_kwh": load_kwh.to_numpy()},
                      index=load_kwh.index)
    battery = Battery(capacity_kwh=cap, power_kw=sizing.c_rate * cap, soc_min=sizing.soc_min,
                      soc_initial=sizing.soc_min)
    flows = greedy(df, battery, Site(export_cap_kw=kwp))
    soc = np.r_[sizing.soc_min, flows["soc"].to_numpy() / cap]
    stats = {
        "annual_mwh": annual_mwh,
        "pv_kwp": kwp,
        "capacity_kwh": cap,
        "efc_per_year": float(np.abs(np.diff(soc)).sum() / 2.0),
        "mean_soc": float(soc.mean()),
        "self_sufficiency": 1.0 - float(flows["imp"].sum()) / float(load_kwh.sum()),
    }
    return soc, stats


def age(soc: np.ndarray, model: str, scalar: float, years: float, temperature_c: float = CENTRAL_TEMPERATURE_C) -> dict:
    life = blast_life(soc, STEP_HOURS * 3600.0, temperature_c, years, model, scalar)
    first, last = life_at(life, 1.0), life_at(life, years)
    out = {
        "fade_y1_pp": 100 * first["fade"],
        f"fade_y{years:g}_pp": 100 * last["fade"],
        f"pp_per_year_{years:g}y": 100 * last["fade"] / years,
        "calendar_share": last["calendar_fade"] / last["fade"] if last["fade"] > 0 else np.nan,
        "cycle_fade_per_efc": last["cycle_fade_per_efc"],
    }
    if years >= CALIBRATION_YEARS:
        out[f"pp_per_year_{CALIBRATION_YEARS}y"] = 100 * life_at(life, CALIBRATION_YEARS)["fade"] / CALIBRATION_YEARS
    return out


def calibrate(soc: np.ndarray, model: str, target_pp_per_year: float, years: float = CALIBRATION_YEARS,
              temperature_c: float = CENTRAL_TEMPERATURE_C, lo: float = 0.25, hi: float = 12.0,
              tol: float = 0.005) -> float:
    """Degradation scalar at which the mean fade over ``years`` equals the target (bisection; fade rises with it)."""
    target = target_pp_per_year * years / 100.0

    def fade(s: float) -> float:
        return life_at(blast_life(soc, STEP_HOURS * 3600.0, temperature_c, years, model, s), years)["fade"]

    if not fade(lo) <= target <= fade(hi):
        raise ValueError(f"target {target_pp_per_year} pp/yr outside the bracket [{lo}, {hi}] for {model}")
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if fade(mid) < target else (lo, mid)
    return round(0.5 * (lo + hi), 2)


def _age_job(args):
    key, soc, model, scalar, years, temp = args
    return key, age(soc, model, scalar, years, temp)


def _calibrate_job(args):
    key, soc, model, target = args
    return key, calibrate(soc, model, target)


def _pool_map(fn, jobs, workers):
    if workers <= 1:
        return [fn(j) for j in jobs]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, jobs, chunksize=4))


def run(load: pd.DataFrame, pv_kwh_per_kwp: pd.Series, years: float = 10, workers: int = 2,
        temperatures: tuple[float, ...] = (10.0, 15.0, 20.0, 25.0, 30.0), sizing: Sizing = Sizing()) -> dict:
    """Operate, calibrate and age; returns the result tables."""
    paths, rows = {}, []
    for col in load.columns:
        soc, stats = household_path(load[col], pv_kwh_per_kwp, sizing)
        paths[col] = soc
        rows.append({"household": col, **stats})
    households = pd.DataFrame(rows).set_index("household")
    order = households["efc_per_year"].sort_values()
    median_household = order.index[(len(order) - 1) // 2]
    ref = paths[median_household]

    cal = _pool_map(_calibrate_job, [((m, t), ref, m, t) for m in BLAST_MODELS for t in FIGGENER_PP_PER_YEAR],
                    workers)
    calibration = pd.Series({k: v for k, v in cal}, name="degradation_scalar")
    calibration.index.names = ["model", "target_pp_per_year"]
    scalars = {name: dict(by_model) for name, by_model in SCALAR_SCENARIOS.items()}
    scalars["field"] = {m: float(calibration[(m, FIGGENER_PP_PER_YEAR[1])]) for m in BLAST_MODELS}

    jobs = [((h, m, sc), paths[h], m, scalars[sc][m], years, CENTRAL_TEMPERATURE_C)
            for h in households.index for m in BLAST_MODELS for sc in scalars]
    fleet = pd.DataFrame([{"household": h, "model": m, "scenario": sc, **res}
                          for (h, m, sc), res in _pool_map(_age_job, jobs, workers)])
    fleet = fleet.merge(households[["efc_per_year", "mean_soc"]], left_on="household", right_index=True)

    jobs = [((t, m, sc), ref, m, scalars[sc][m], years, t) for t in temperatures for m in BLAST_MODELS
            for sc in scalars]
    temperature = pd.DataFrame([{"temperature_c": t, "model": m, "scenario": sc, **res}
                                for (t, m, sc), res in _pool_map(_age_job, jobs, workers)])
    return {"households": households, "median_household": median_household, "calibration": calibration,
            "scalars": scalars, "fleet": fleet, "temperature": temperature, "years": years, "sizing": sizing}


# --- Report ----------------------------------------------------------------------------------------------------------

def _md(frame: pd.DataFrame, floatfmt: str = "{:.2f}") -> str:
    cols = list(frame.columns)
    head = "| " + " | ".join(str(c) for c in cols) + " |\n|" + "|".join("---" for _ in cols) + "|\n"
    body = ""
    for _, r in frame.iterrows():
        cells = [floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v) for v in r]
        body += "| " + " | ".join(cells) + " |\n"
    return head + body


def _q(s: pd.Series) -> str:
    return f"{s.median():.2f} ({s.min():.2f}-{s.max():.2f})"


def summary_markdown(res: dict, capex_per_kwh: float = 1000.0) -> str:
    hh, fleet, years = res["households"], res["fleet"], res["years"]
    y = f"{years:g}"
    ops = pd.DataFrame([
        {"quantity": "equivalent full cycles per year", "median (min-max)": _q(hh["efc_per_year"])},
        {"quantity": "mean state of charge", "median (min-max)": _q(hh["mean_soc"])},
        {"quantity": "self-sufficiency", "median (min-max)": _q(hh["self_sufficiency"])},
        {"quantity": "annual load, MWh", "median (min-max)": _q(hh["annual_mwh"])},
    ])
    fade_rows = []
    for (m, sc), g in fleet.groupby(["model", "scenario"], sort=False):
        fade_rows.append({"model": m, "scenario": sc, "scalar": res["scalars"][sc][m],
                          "year 1, pp": _q(g["fade_y1_pp"]),
                          f"mean over {CALIBRATION_YEARS} y, pp/yr": _q(g[f"pp_per_year_{CALIBRATION_YEARS}y"]),
                          f"mean over {y} y, pp/yr": _q(g[f"pp_per_year_{y}y"]),
                          f"calendar share at {y} y": f"{g['calendar_share'].median():.2f}"})
    cal = res["calibration"].unstack("target_pp_per_year")
    cal.columns = [f"{c:g} pp/yr" for c in cal.columns]
    cal = cal.reset_index()
    temp = res["temperature"]
    tt = temp[temp["scenario"].isin(["lab", "field"])].pivot_table(
        index="temperature_c", columns=["model", "scenario"], values=f"pp_per_year_{y}y")
    tt.columns = [f"{m} {sc}" for m, sc in tt.columns]
    tt = tt.reset_index()
    wear = []
    for (m, sc), g in fleet.groupby(["model", "scenario"], sort=False):
        per_efc = float(g["cycle_fade_per_efc"].median())
        wear.append({"model": m, "scenario": sc, "cycle fade per 100 EFC, pp": 1e4 * per_efc,
                     f"wear cost, PLN/kWh at {capex_per_kwh:g} PLN/kWh": wear_cost_per_kwh(capex_per_kwh, per_efc)})
    s = res["sizing"]
    return f"""# Ageing field check

Generated by `rcebat fieldcheck` (module `rcebattery.fieldcheck`). Data: HTW Berlin household profiles (Tjaden et
al. 2015, not redistributed) and PVGIS-SARAH3 PV for Warsaw, 2010. Ageing: NREL BLAST-Lite LFP cell models.

Setup: controller C1 (charge from PV surplus, discharge to the house) on each of the {len(hh)} households; PV kWp =
{s.kwp_per_mwh:g} x annual MWh, battery kWh = {s.kwh_per_kwp:g} x kWp, power {s.c_rate:g} C, SoC {s.soc_min:.0%}-100 %;
the year's SoC path repeated for {y} years at {CENTRAL_TEMPERATURE_C:g} C. The field scalar is fitted on the household
with the median cycle count ({res['median_household']}).

## Operation under C1 (benchmark: about 200 equivalent full cycles a year)

{_md(ops)}
## Fade at {CENTRAL_TEMPERATURE_C:g} C across households (benchmark: 2-3 points a year, Figgener et al. 2024)

{_md(pd.DataFrame(fade_rows))}
## Field scalar: degradation_scalar giving the target mean fade over {CALIBRATION_YEARS} years

{_md(cal)}
`SCALAR_SCENARIOS["field"]` in `rcebattery/ageing.py` holds the {FIGGENER_PP_PER_YEAR[1]:g} pp/yr column.

## Temperature, median household, mean fade over {y} years (pp/yr)

{_md(tt)}
## Wear cost for the optimiser (cycle part only, mean over {y} years, fleet median)

{_md(pd.DataFrame(wear), "{:.3f}")}
Scale the wear cost in proportion to the replacement cost per kWh; it assumes write-off at 20 % fade and 95 %
discharge efficiency (`rcebattery.ageing.wear_cost_per_kwh`).
"""


def write(res: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    res["households"].round(4).to_csv(out_dir / "households.csv")
    res["fleet"].round(6).to_csv(out_dir / "fade.csv", index=False)
    res["calibration"].to_csv(out_dir / "calibration.csv")
    res["temperature"].round(6).to_csv(out_dir / "temperature.csv", index=False)
    (out_dir / "summary.md").write_text(summary_markdown(res))
