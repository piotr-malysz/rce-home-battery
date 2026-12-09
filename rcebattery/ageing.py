"""Ex-post ageing of the battery from its state-of-charge path.

Every controller is scored on this model, independent of any ageing cost used inside an optimiser
(PLAN.md, "Ageing evaluation"):
- cycle fade: rainflow counting (ASTM E1049, via the ``rainflow`` package) of the SoC path, Miner's sum against a
  depth-of-discharge life curve N(d) = n_ref * (d / d_ref) ** (-k);
- calendar fade: square-root-of-time law whose rate depends on the time-weighted mean SoC.

The parameter values below are ILLUSTRATIVE, not calibrated. Before any hypothesis is tested they are fitted to the
Naumann et al. LFP data and checked against Figgener et al. (about 200 equivalent full cycles and 2-3 points of
fade a year for PV-only home storage); see PLAN.md, "Checks".
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import rainflow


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
