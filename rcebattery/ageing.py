"""Ex-post ageing of the battery from its state-of-charge path.

Every controller is scored on the same ageing model, independent of any ageing cost used inside an optimiser
(PLAN.md, "Ageing evaluation").

Evaluation models (``AGEING_MODELS``), each run on the SoC path repeated over the battery's life by
``simulate_life``:
- ``naumann_lfp``: the Naumann et al. calendar (2018) and cycle (2020) models with their published coefficients;
- ``lfp_250ah`` and ``lfp_sony_murata``: NREL BLAST-Lite LFP cell models (vendored in ``rcebattery._blast``).
Cell temperature can vary in time: ``cell_temperature`` adds self-heating to the room temperature (lumped model).
Each model runs with a ``degradation_scalar`` per scenario (``SCALAR_SCENARIOS``):
- ``lab``: the cell model as identified on laboratory data;
- ``pack``: BLAST-Lite's own rule of thumb that packs live 20-30 % shorter than cells;
- ``field``: scaled so that PV-only operation of the median HTW household loses 2.5 points of capacity a year,
  the middle of the 2-3 points Figgener et al. (2024) measured on 21 home storage systems.
The field scalars come from ``rcebattery.fieldcheck`` (results/fieldcheck/summary.md).
Headline (PLAN.md, "Ageing evaluation"): ``naumann_lfp`` with ``lab``; the other eight combinations are reported
beside it.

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


# --- Evaluation models: names, scenarios; BLAST-Lite cells ----------------------------------------------------------

BLAST_MODELS = {
    "lfp_250ah": Lfp_Gr_250AhPrismatic,  # large-format prismatic LFP, the cell format of current home batteries
    "lfp_sony_murata": Lfp_Gr_SonyMurata3Ah_Battery,  # identified on the Naumann et al. (TUM) LFP ageing data
}
AGEING_MODELS = ("naumann_lfp", *BLAST_MODELS)

# Degradation scalars, registered in PLAN.md ("Ageing evaluation") before any backtest. ``field`` was fitted by
# ``rcebattery.fieldcheck`` (C1 on the median HTW household, the ``median`` device, 20 C room temperature plus
# self-heating, 8 years, target 2.5 points a year).
SCALAR_SCENARIOS = {
    "lab": {"naumann_lfp": 1.0, "lfp_250ah": 1.0, "lfp_sony_murata": 1.0},
    "pack": {"naumann_lfp": 1.33, "lfp_250ah": 1.33, "lfp_sony_murata": 1.33},
    "field": {"naumann_lfp": 1.21, "lfp_250ah": 3.63, "lfp_sony_murata": 3.45},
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


# --- Evaluation model: Naumann et al. LFP model as published ---------------------------------------------------------

# Naumann et al., J. Energy Storage 17 (2018) 153-169 (calendar) and J. Power Sources 451 (2020) 227666 (cycle), cell
# Sony/Murata US26650FTC1. Coefficients as transcribed in TUM simses 2.1.1 (BSD-3-Clause,
# simses/model/degradation/sony_lfp_*.py). Capacity loss in per unit; calendar time in seconds.
NAUMANN = {
    "k_ref": 1.2571e-05,  # calendar rate at 25 C, per sqrt(s)
    "ea": 17126.0,  # J/mol
    "c_soc": 2.8575,
    "d_soc": 0.60225,
    "t_ref_c": 25.0,
    "a_crate": 0.0630,
    "b_crate": 0.0971,
    "c_dod": 4.0253,
    "d_dod": 1.0923,
}
_R_GAS = 8.3144598


def half_cycles(soc, step_s: float) -> pd.DataFrame:
    """Half-cycles between SoC direction reversals, as simses' ``HalfCycleDetector`` finds them.

    Steps without SoC change are skipped (they neither end a half-cycle nor add time). Columns: ``end`` (index of the
    SoC sample that closes the half-cycle), ``dod``, ``c_rate`` (dod per hour of movement), ``fec`` (dod / 2). A
    half-cycle still open at the end of the path is not counted.
    """
    soc = np.asarray(soc, dtype=float)
    d = np.diff(soc)
    moving = np.flatnonzero(d != 0.0)
    if moving.size < 2:
        return pd.DataFrame(columns=["end", "dod", "c_rate", "fec"])
    sign = np.sign(d[moving])
    turn = np.flatnonzero(sign[1:] != sign[:-1]) + 1  # positions in ``moving`` where a new direction starts
    starts = np.r_[0, turn]
    rows = []
    for a, b in zip(starts[:-1], starts[1:]):
        first, last = moving[a], moving[b - 1]  # steps of this half-cycle
        dod = abs(soc[last + 1] - soc[first])
        hours = (b - a) * step_s / 3600.0
        rows.append((last + 1, dod, dod / hours if hours > 0 else 0.0, dod / 2.0))
    return pd.DataFrame(rows, columns=["end", "dod", "c_rate", "fec"])


def naumann_life(soc, step_s: float, temperature_c, years: float, degradation_scalar: float = 1.0) -> pd.DataFrame:
    """Naumann calendar and cycle capacity loss, the SoC path repeated until ``years`` have passed.

    Both parts follow square-root laws with virtual time (calendar) or virtual cycle count (cycle) carried across
    changing stress, as in simses; that is the same as loss = sqrt(sum of stress^2 x increment). Calendar stress uses
    each step's end SoC and temperature; cycle stress uses each half-cycle's depth and C-rate (C-rate capped at 1,
    the range of the cycle tests). The SoC path is taken as periodic: every repetition has the first one's
    half-cycles. Returns the same columns as ``blast_life``, one row per day.
    """
    soc = np.asarray(soc, dtype=float)
    n = soc.size - 1
    temp = np.broadcast_to(np.asarray(temperature_c, dtype=float), soc.shape)[1:]
    p = NAUMANN
    k_t = p["k_ref"] * np.exp(-p["ea"] / _R_GAS * (1.0 / (temp + 273.15) - 1.0 / (p["t_ref_c"] + 273.15)))
    k_soc = p["c_soc"] * (soc[1:] - 0.5) ** 3 + p["d_soc"]
    cal_sq = np.cumsum((degradation_scalar * k_t * k_soc) ** 2 * step_s)  # sum of stress^2 dt, per step
    hc = half_cycles(soc, step_s)
    cyc_inc = np.zeros(n)
    if not hc.empty:
        stress = (p["a_crate"] * hc["c_rate"].clip(upper=1.0) + p["b_crate"]) * (p["c_dod"] * (hc["dod"] - 0.6) ** 3
                                                                                + p["d_dod"])
        np.add.at(cyc_inc, hc["end"].to_numpy(int) - 1, (degradation_scalar * stress) ** 2 * hc["fec"])
    cyc_sq = np.cumsum(cyc_inc)
    efc = np.cumsum(np.abs(np.diff(soc))) / 2.0
    steps_per_day = max(int(round(86400.0 / step_s)), 1)
    path_years = n * step_s / (365.0 * 86400.0)
    reps = int(np.ceil(years / path_years - 1e-9))
    rows = [(0.0, 0.0, 0.0, 0.0)]
    for r in range(reps):
        for i in range(steps_per_day - 1, n, steps_per_day):
            rows.append((r * path_years + (i + 1) * step_s / (365.0 * 86400.0),
                         r * efc[-1] + efc[i], r * cal_sq[-1] + cal_sq[i], r * cyc_sq[-1] + cyc_sq[i]))
    t, e, cs, ys = (np.array(c) for c in zip(*rows))
    calendar = np.sqrt(cs)
    cycle = np.sqrt(ys) / 100.0
    return pd.DataFrame({"years": t, "efc": e, "q": 1.0 - calendar - cycle, "cycle_loss": cycle,
                         "calendar_loss": calendar})


def naumann_soc_stress(soc) -> np.ndarray:
    """g(s) = k_SoC(s)^2, the SoC part of the squared calendar stress in ``naumann_life``."""
    s = np.asarray(soc, dtype=float)
    return (NAUMANN["c_soc"] * (s - 0.5) ** 3 + NAUMANN["d_soc"]) ** 2


def calendar_cost_lines(capacity_kwh: float, replacement_cost_per_kwh: float, soc_min: float = 0.05,
                        soc_max: float = 1.0, temperature_c: float = 20.0, years: float = 10.0,
                        soc_ref: float = 0.35, end_of_life_fade: float = 0.20, step_s: float = 900.0,
                        scale: float = 1.0, grid: float = 0.05) -> list[tuple[float, float]]:
    """Calendar ageing cost of holding energy, for the optimiser (PLAN.md, "C5"): lines (a, b) such that the cost of
    one step with E kWh stored is max_j (a_j + b_j E), PLN per step.

    In ``naumann_life`` the calendar loss after the life L is C = sqrt(sum (k_T k_SoC)^2 dt). With a one-year path
    repeated over ``years``, one step at SoC s changes the annual ageing cost (K c_repl / fade_eol x C / years) by
    A g(s), g = k_SoC^2, A = (K c_repl / fade_eol) k_T dt / (2 sqrt(L g(soc_ref))). The LP needs a convex cost, so g is
    replaced by its lower convex envelope on a ``grid`` of SoC from ``soc_min`` to ``soc_max``. ``scale`` multiplies
    the whole cost. Self-heating is left out (``temperature_c`` is the room)."""
    p = NAUMANN
    k_t = p["k_ref"] * np.exp(-p["ea"] / _R_GAS * (1.0 / (temperature_c + 273.15) - 1.0 / (p["t_ref_c"] + 273.15)))
    life_s = years * 365.0 * 86400.0
    a_coef = scale * capacity_kwh * replacement_cost_per_kwh / end_of_life_fade * k_t * step_s / (
        2.0 * np.sqrt(life_s * float(naumann_soc_stress(soc_ref))))
    s = np.round(np.arange(soc_min, soc_max + 1e-9, grid), 6)
    if s[-1] < soc_max - 1e-9:
        s = np.r_[s, soc_max]
    y = naumann_soc_stress(s)
    hull: list[tuple[float, float]] = []
    for pt in zip(s, y):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (pt[1] - y1) - (y2 - y1) * (pt[0] - x1) <= 0:
                hull.pop()
            else:
                break
        hull.append(pt)
    lines = []
    for (x1, y1), (x2, y2) in zip(hull, hull[1:]):
        m = (y2 - y1) / (x2 - x1)
        lines.append((float(a_coef * (y1 - m * x1)), float(a_coef * m / capacity_kwh)))
    return lines


def simulate_life(soc, step_s: float, temperature_c, years: float, model: str = "naumann_lfp",
                  degradation_scalar: float = 1.0) -> pd.DataFrame:
    """Capacity history of any model in ``AGEING_MODELS`` (columns as in ``blast_life``)."""
    if model == "naumann_lfp":
        return naumann_life(soc, step_s, temperature_c, years, degradation_scalar)
    if model in BLAST_MODELS:
        return blast_life(soc, step_s, temperature_c, years, model, degradation_scalar)
    raise ValueError(f"unknown ageing model {model!r}; choose from {AGEING_MODELS}")


# --- Cell temperature: room temperature plus self-heating (lumped model) ---------------------------------------------

@dataclass(frozen=True)
class Thermal:
    """One thermal node for the battery cabinet: C dT/dt = P_loss - hA (T - T_room).

    Defaults are estimates, not measurements (PLAN.md, review item 14): about 10 kg of LFP pack per kWh at
    1.1 kJ/(kg K), a cabinet of about 1.6 m^2 per 10 kWh with natural convection (h ~ 5 W/(m^2 K)), and cell losses of
    2.5 % of the power through the cells in each direction (HTW 2026: battery round trip 87.9-97.1 %). Fit them to the
    Figgener et al. pack and room temperatures when those are used.
    """

    heat_capacity_j_per_k_per_kwh: float = 11e3
    conductance_w_per_k_at_10kwh: float = 8.0
    cell_loss_share: float = 0.025


def cell_temperature(cell_power_kw, capacity_kwh: float, room_c, step_s: float,
                     thermal: Thermal = Thermal()) -> np.ndarray:
    """Cell temperature at each SoC sample (one more value than steps), starting at room temperature.

    ``cell_power_kw`` is the absolute power through the cells in each step (charge or discharge). Exact update of
    the first-order model for a constant loss within a step.
    """
    p = np.asarray(cell_power_kw, dtype=float)
    room = np.broadcast_to(np.asarray(room_c, dtype=float), (p.size + 1,))
    if capacity_kwh <= 0:
        return room.copy()
    c = thermal.heat_capacity_j_per_k_per_kwh * capacity_kwh
    ha = thermal.conductance_w_per_k_at_10kwh * (capacity_kwh / 10.0) ** (2.0 / 3.0)
    a = np.exp(-step_s * ha / c)
    gain = thermal.cell_loss_share * 1000.0 * np.abs(p) / ha  # steady-state rise for each step's loss, K
    rise = np.zeros(p.size + 1)
    for i in range(p.size):
        rise[i + 1] = rise[i] * a + gain[i] * (1.0 - a)
    return room + rise
