"""Ex-post ageing of the battery from its state-of-charge path.

Every controller is scored on the same ageing model, independent of any ageing cost used inside an optimiser
(PLAN.md, "Ageing evaluation").

Evaluation model: NREL BLAST-Lite LFP cell models (vendored in ``rcebattery._blast``), run on the SoC path repeated
over the battery's life, with a ``degradation_scalar`` per scenario (``SCALAR_SCENARIOS``):
- ``lab``: the cell model as identified on laboratory data;
- ``pack``: BLAST-Lite's own rule of thumb that packs live 20-30 % shorter than cells;
- ``field``: scaled so that PV-only operation of the median HTW household loses 2.5 points of capacity a year,
  the middle of the 2-3 points Figgener et al. (2024) measured on 21 home storage systems.
The field scalars come from ``rcebattery.fieldcheck`` (results/fieldcheck/summary.md).

Quick model (``CycleLife``, ``CalendarLife``, ``ageing_summary``): rainflow counting with Miner's rule and a
square-root-of-time calendar law. Its parameters are ILLUSTRATIVE; it is kept for fast unit tests and the synthetic
demo, and is not used to test any hypothesis.
"""

from __future__ import annotations

import contextlib
import io
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
import rainflow

from ._blast import Lfp_Gr_250AhPrismatic, Lfp_Gr_SonyMurata3Ah_Battery


@dataclass(frozen=True)
class CycleLife:
    n_ref: float = 6000.0  # ILLUSTRATIVE: cycles to end of life at d_ref
    d_ref: float = 0.8
    k: float = 1.0
    fade_at_end_of_life: float = 0.20


@dataclass(frozen=True)
class CalendarLife:
    rate_at_ref: float = 0.0015  # ILLUSTRATIVE: fade per sqrt(day) at soc_ref and 25 C
    soc_ref: float = 0.5
    soc_slope: float = 1.0  # relative change in rate per unit of SoC above soc_ref


def soc_fraction(flows: pd.DataFrame, capacity_kwh: float) -> pd.Series:
    if capacity_kwh <= 0:
        return pd.Series(0.0, index=flows.index)
    return flows["soc"] / capacity_kwh


def equivalent_full_cycles(soc: pd.Series) -> float:
    """Total SoC travel divided by two (one full cycle = 0 -> 1 -> 0)."""
    return float(np.abs(np.diff(soc.to_numpy(float))).sum() / 2.0)


def counted_cycles(soc: pd.Series) -> pd.DataFrame:
    """Rainflow cycles: depth (range of SoC) and count (1.0 or 0.5)."""
    rows = [(rng, mean, count) for rng, mean, count, _, _ in rainflow.extract_cycles(soc.to_numpy(float))]
    return pd.DataFrame(rows, columns=["depth", "mean_soc", "count"])


def cycle_damage(cycles: pd.DataFrame, life: CycleLife = CycleLife()) -> float:
    """Miner's sum: share of cycle life used."""
    if cycles.empty:
        return 0.0
    d = cycles["depth"].clip(lower=1e-9)
    n_allowed = life.n_ref * (d / life.d_ref) ** (-life.k)
    return float((cycles["count"] / n_allowed).sum())


def calendar_fade(soc: pd.Series, life: CalendarLife = CalendarLife()) -> float:
    """Capacity fade from storage over the span of ``soc`` (fraction of nominal capacity)."""
    if len(soc) < 2:
        return 0.0
    days = (soc.index[-1] - soc.index[0]).total_seconds() / 86400.0
    rate = life.rate_at_ref * max(0.0, 1.0 + life.soc_slope * (float(soc.mean()) - life.soc_ref))
    return rate * np.sqrt(max(days, 0.0))


def ageing_summary(flows: pd.DataFrame, capacity_kwh: float, cycle_life: CycleLife = CycleLife(),
                   calendar_life: CalendarLife = CalendarLife()) -> dict:
    soc = soc_fraction(flows, capacity_kwh)
    cyc = counted_cycles(soc)
    damage = cycle_damage(cyc, cycle_life)
    cycle_fade = damage * cycle_life.fade_at_end_of_life
    cal_fade = calendar_fade(soc, calendar_life) if capacity_kwh > 0 else 0.0
    return {
        "equivalent_full_cycles": equivalent_full_cycles(soc),
        "rainflow_cycles": float(cyc["count"].sum()) if not cyc.empty else 0.0,
        "mean_soc": float(soc.mean()),
        "cycle_fade": cycle_fade,
        "calendar_fade": cal_fade,
        "total_fade": cycle_fade + cal_fade,
    }


# --- Evaluation model: BLAST-Lite cells, scaled per scenario ---------------------------------------------------------

BLAST_MODELS = {
    "lfp_250ah": Lfp_Gr_250AhPrismatic,  # large-format prismatic LFP, the cell format of current home batteries
    "lfp_sony_murata": Lfp_Gr_SonyMurata3Ah_Battery,  # identified on the Naumann et al. (TUM) LFP ageing data
}

# Degradation scalars, registered in PLAN.md ("Ageing evaluation") before any backtest. ``field`` was fitted by
# ``rcebattery.fieldcheck`` (C1 on the median HTW household, 20 C, 8 years, target 2.5 points a year).
SCALAR_SCENARIOS = {
    "lab": {"lfp_250ah": 1.0, "lfp_sony_murata": 1.0},
    "pack": {"lfp_250ah": 1.33, "lfp_sony_murata": 1.33},
    "field": {"lfp_250ah": 3.65, "lfp_sony_murata": 3.74},
}


def _cycle_loss(cell) -> np.ndarray:
    o = cell.outputs
    if "q_LLI_EFC" in o:  # Sony-Murata: cycling loss plus break-in, both driven by EFC
        return (1.0 - o["q_LLI_EFC"]) + (1.0 - o["q_BreakIn_EFC"])
    return 1.0 - o["q_EFC"]


def blast_life(soc, step_s: float, temperature_c, years: float, model: str = "lfp_250ah",
               degradation_scalar: float = 1.0) -> pd.DataFrame:
    """Repeat a SoC path (fraction of nominal capacity) until ``years`` have passed and return the capacity history.

    Columns: ``years``, ``efc`` (equivalent full cycles so far), ``q`` (remaining capacity, 1 = new), and the loss
    split into ``cycle_loss`` (EFC-driven, including break-in) and ``calendar_loss`` (time-driven).

    BLAST-Lite rescales the SoC swings as capacity fades, so the energy moved per cycle stays the same and the depth
    of discharge grows with age. Its sigmoid state update prints a warning and stops a state once it passes its
    current asymptote; that output is silenced here.
    """
    soc = np.asarray(soc, dtype=float)
    temp = np.broadcast_to(np.asarray(temperature_c, dtype=float), soc.shape).copy()
    t = np.arange(soc.size, dtype=float) * float(step_s)
    cell = BLAST_MODELS[model](degradation_scalar=degradation_scalar)
    with warnings.catch_warnings(), np.errstate(invalid="ignore", divide="ignore"), \
            contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter("ignore", RuntimeWarning)
        cell.simulate_battery_life({"Time_s": t, "SOC": soc, "Temperature_C": temp}, threshold_time=years)
    q = np.asarray(cell.outputs["q"], dtype=float)
    cyc = np.asarray(_cycle_loss(cell), dtype=float)
    return pd.DataFrame({
        "years": np.asarray(cell.stressors["t_days"], dtype=float) / 365.0,
        "efc": np.asarray(cell.stressors["efc"], dtype=float),
        "q": q,
        "cycle_loss": cyc,
        "calendar_loss": 1.0 - q - cyc,
    })


def life_at(life: pd.DataFrame, years: float) -> dict:
    """Fade and its parts after ``years``, linearly interpolated in the capacity history."""
    if years > life["years"].iloc[-1] + 1e-9:
        raise ValueError(f"history covers {life['years'].iloc[-1]:.2f} years, asked for {years}")

    def at(col: str) -> float:
        return float(np.interp(years, life["years"], life[col]))

    efc = at("efc")
    return {
        "years": years,
        "fade": 1.0 - at("q"),
        "cycle_fade": at("cycle_loss"),
        "calendar_fade": at("calendar_loss"),
        "efc": efc,
        "cycle_fade_per_efc": at("cycle_loss") / efc if efc > 0 else 0.0,
    }


def wear_cost_per_kwh(capex_per_kwh: float, cycle_fade_per_efc: float, end_of_life_fade: float = 0.20,
                      eta_discharge: float = 0.95) -> float:
    """Ageing cost of delivering one kWh from the battery, for the optimiser's objective (PLN per kWh delivered).

    One equivalent full cycle takes one nominal capacity out of the cells, and a kWh delivered takes
    ``1 / eta_discharge`` out of them. The battery is written off at ``end_of_life_fade``, so a point of fade costs
    ``capex_per_kwh / end_of_life_fade`` per kWh of capacity. Only the cycle part of ageing enters: calendar fade
    happens whatever the controller does (its dependence on the SoC level is not priced in the LP).
    """
    if end_of_life_fade <= 0 or eta_discharge <= 0:
        raise ValueError("end_of_life_fade and eta_discharge must be positive")
    return capex_per_kwh * cycle_fade_per_efc / end_of_life_fade / eta_discharge
