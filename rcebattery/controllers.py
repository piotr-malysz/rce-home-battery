"""Battery controllers on a 15-minute grid.

Every controller returns the same flow table (kWh per step) so that all of them can be settled and aged the same
way:

    pv_load   PV used directly by the house          dis_load  battery to house
    pv_ch     PV into the battery                    dis_exp   battery to grid
    pv_exp    PV to grid                             imp       grid to house
    curt      PV curtailed                           grid_ch   grid to battery (off in the main run)
    soc       energy in the battery at the end of the step, kWh

Implemented: C0 (no battery), C1 (greedy self-consumption) and C* (perfect-foresight LP, rolling by day with a
one-day look-ahead). The forecast-driven controllers C2-C4 come next (PLAN.md, "Controllers").
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog

try:  # optional, faster path to the same solver
    import highspy as _highspy
except ImportError:  # pragma: no cover
    _highspy = None

from . import STEP_HOURS

FLOW_COLUMNS = ["pv_load", "pv_ch", "pv_exp", "curt", "dis_load", "dis_exp", "imp", "grid_ch", "soc"]


@dataclass(frozen=True)
class Battery:
    capacity_kwh: float
    power_kw: float
    eta_charge: float = 0.95
    eta_discharge: float = 0.95
    soc_min: float = 0.05
    soc_max: float = 1.0
    soc_initial: float = 0.5

    @property
    def e_min(self) -> float:
        return self.soc_min * self.capacity_kwh

    @property
    def e_max(self) -> float:
        return self.soc_max * self.capacity_kwh


@dataclass(frozen=True)
class Site:
    """Connection limits. ``export_cap_kw`` is the PV power: from 2026-12-01 PV and battery together may not feed
    more than that into the grid."""

    export_cap_kw: float
    allow_grid_charging: bool = False


def _check_inputs(df: pd.DataFrame) -> None:
    missing = {"pv_kwh", "load_kwh"} - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if (df[["pv_kwh", "load_kwh"]] < 0).any().any():
        raise ValueError("pv_kwh and load_kwh must be non-negative")


def no_battery(df: pd.DataFrame, site: Site) -> pd.DataFrame:
    """C0."""
    return greedy(df, Battery(capacity_kwh=0.0, power_kw=0.0, soc_initial=0.0, soc_min=0.0), site)


def greedy(df: pd.DataFrame, battery: Battery, site: Site, device=None) -> pd.DataFrame:
    """C1: charge from PV surplus, discharge to cover the house, never trade with the grid.

    With a ``plant.Device`` the battery runs on that device's losses (part-load discharge losses, standby drawn from
    the grid when idle, reported in an extra ``standby`` column); without one, on the constant efficiencies of
    ``battery``.
    """
    _check_inputs(df)
    pv = df["pv_kwh"].to_numpy(float)
    load = df["load_kwh"].to_numpy(float)
    n = len(df)
    out = np.zeros((n, len(FLOW_COLUMNS)))
    standby = np.zeros(n)
    p_step = battery.power_kw * STEP_HOURS
    cap_step = site.export_cap_kw * STEP_HOURS
    eta_ch = device.eta_charge if device is not None else battery.eta_charge
    standby_step = device.standby_w / 1000.0 * STEP_HOURS if device is not None else 0.0
    e = battery.soc_initial * battery.capacity_kwh
    for t in range(n):
        pv_load = min(pv[t], load[t])
        surplus = pv[t] - pv_load
        deficit = load[t] - pv_load
        ch = min(surplus, p_step, max(battery.e_max - e, 0.0) / eta_ch) if battery.capacity_kwh else 0.0
        e += ch * eta_ch
        rest = surplus - ch
        pv_exp = min(rest, cap_step)
        curt = rest - pv_exp
        if not battery.capacity_kwh:
            dis = 0.0
        elif device is None:
            dis = min(deficit, p_step, max(e - battery.e_min, 0.0) * battery.eta_discharge)
            e -= dis / battery.eta_discharge if dis else 0.0
        else:
            dis = device.ac_to_deliver(min(deficit, p_step), max(e - battery.e_min, 0.0))
            e -= device.discharge_dc_kwh(dis)
        imp = deficit - dis
        out[t] = [pv_load, ch, pv_exp, curt, dis, 0.0, imp, 0.0, e]
        if battery.capacity_kwh and ch <= 1e-12 and dis <= 1e-12:
            standby[t] = standby_step
    flows = pd.DataFrame(out, index=df.index, columns=FLOW_COLUMNS)
    if device is not None:
        flows["standby"] = standby
    return flows


def _lp_window(
    pv: np.ndarray,
    load: np.ndarray,
    import_price: np.ndarray,
    export_price: np.ndarray,
    battery: Battery,
    site: Site,
    e0: float,
    wear_cost_per_kwh: float,
    terminal_value: float = 0.0,
    dis_exp_max: np.ndarray | None = None,
    build_only: bool = False,
    calendar_lines: list[tuple[float, float]] | None = None,
    cap_deficit: bool = True,
):
    """Solve one window. Variables per step, in FLOW_COLUMNS order (built with array operations).

    ``terminal_value`` credits each kWh left in the battery at the end of the window (PLN/kWh); ``dis_exp_max``
    caps battery export per step (kWh), e.g. zero where exporting is not allowed. ``calendar_lines`` = [(a, b), ...]
    adds a convex cost of holding energy, max_j (a_j + b_j soc) PLN per step, through one extra variable per step
    (``ageing.calendar_cost_lines``). ``build_only`` returns the LP (c, a_eq, b_eq, a_ub, b_ub, lower, upper)
    instead of solving it, for stacking scenarios (without calendar lines only).

    ``cap_deficit`` (review of 2026-12-11, question 1): with a house deficit d above the battery's energy per step P,
    the hull row d x dis_exp <= (P - d) x dis_load forces dis_load = 0, so the plan never let the battery serve a
    house that needs more than its power. True caps d at P, the intended hull; False reproduces the results before
    2026-12-11 (until 2026-12-13 the module switch ``CAP_DEFICIT_IN_HULL``)."""
    n = len(pv)
    k = len(FLOW_COLUMNS)
    PV_LOAD, PV_CH, PV_EXP, CURT, DIS_LOAD, DIS_EXP, IMP, GRID_CH, SOC = range(k)
    t = np.arange(n)
    base = t * k

    c = np.zeros((n, k))
    c[:, IMP] = import_price
    c[:, GRID_CH] = import_price
    c[:, PV_EXP] = -np.asarray(export_price)
    c[:, DIS_EXP] = -np.asarray(export_price) + wear_cost_per_kwh
    c[:, DIS_LOAD] = wear_cost_per_kwh
    c[-1, SOC] -= terminal_value

    def block(row_of_t, terms):
        rows = np.concatenate([row_of_t for _ in terms])
        cols = np.concatenate([base + j for j, _ in terms])
        vals = np.concatenate([np.broadcast_to(np.asarray(val, dtype=float), (n,)) for _, val in terms])
        return rows, cols, vals

    eq = [block(3 * t, [(PV_LOAD, 1.0), (PV_CH, 1.0), (PV_EXP, 1.0), (CURT, 1.0)]),  # PV split
          block(3 * t + 1, [(PV_LOAD, 1.0), (DIS_LOAD, 1.0), (IMP, 1.0)]),  # house balance
          block(3 * t + 2, [(SOC, 1.0), (PV_CH, -battery.eta_charge), (GRID_CH, -battery.eta_charge),
                            (DIS_LOAD, 1.0 / battery.eta_discharge), (DIS_EXP, 1.0 / battery.eta_discharge)]),
          (3 * t[1:] + 2, base[:-1] + SOC, -np.ones(n - 1))]  # storage balance links to the previous step
    rows, cols, vals = (np.concatenate(x) for x in zip(*eq))
    a_eq = sparse.csr_matrix((vals, (rows, cols)), shape=(3 * n, n * k))
    b_eq = np.zeros(3 * n)
    b_eq[3 * t] = pv
    b_eq[3 * t + 1] = load
    b_eq[2] = e0

    # Physics at the meter: PV serves the house first, so pv_load is fixed at min(pv, load). The battery also serves
    # the house first; within a step it can still alternate between full discharge and rest, which lets it export
    # while the house imports in part of the step. The convex hull of that is d * dis_exp <= (P - d) * dis_load,
    # with d the house deficit and P the battery's energy per step (no export once d >= P).
    deficit = load - np.minimum(pv, load)
    p_bat = battery.power_kw * STEP_HOURS
    if cap_deficit:  # review 2026-12-11, Q1: a deficit above the battery's power must not stop discharge
        deficit = np.minimum(deficit, p_bat)
    ub = [block(4 * t, [(PV_EXP, 1.0), (DIS_EXP, 1.0)]),
          block(4 * t + 1, [(PV_CH, 1.0), (GRID_CH, 1.0)]),
          block(4 * t + 2, [(DIS_LOAD, 1.0), (DIS_EXP, 1.0)]),
          block(4 * t + 3, [(DIS_EXP, deficit), (DIS_LOAD, -(p_bat - deficit))])]
    rows, cols, vals = (np.concatenate(x) for x in zip(*ub))
    a_ub = sparse.csr_matrix((vals, (rows, cols)), shape=(4 * n, n * k))
    b_ub = np.zeros(4 * n)
    b_ub[4 * t] = site.export_cap_kw * STEP_HOURS
    b_ub[4 * t + 1] = p_bat
    b_ub[4 * t + 2] = p_bat

    lb = np.zeros((n, k))
    hi = np.full((n, k), np.inf)
    lb[:, SOC], hi[:, SOC] = battery.e_min, battery.e_max
    if not site.allow_grid_charging:
        hi[:, GRID_CH] = 0.0
    lb[:, PV_LOAD] = hi[:, PV_LOAD] = np.minimum(pv, load)
    if dis_exp_max is not None:
        hi[:, DIS_EXP] = np.minimum(hi[:, DIS_EXP], dis_exp_max)
    lp = (c.ravel(), a_eq, b_eq, a_ub, b_ub, lb.ravel(), hi.ravel())
    if calendar_lines:
        if build_only:
            raise ValueError("calendar_lines cannot be stacked into scenarios")
        lp = _with_calendar(lp, n, k, SOC, calendar_lines)
        return solve_lp(*lp)[: n * k].reshape(n, k)
    if build_only:
        return lp
    return solve_lp(*lp).reshape(n, k)


def _with_calendar(lp, n: int, k: int, soc_col: int, lines: list[tuple[float, float]]):
    """Add z_t >= a_j + b_j soc_t for every line j and step t, with z_t >= 0 costed at 1 (epigraph of a convex,
    positive cost)."""
    c, a_eq, b_eq, a_ub, b_ub, lb, ub = lp
    m = len(lines)
    t = np.arange(n)
    rows = (t[:, None] * m + np.arange(m)[None, :]).ravel()  # one row per step and line
    soc_cols = np.repeat(t * k + soc_col, m)
    z_cols = n * k + np.repeat(t, m)
    slopes = np.tile([b for _, b in lines], n)
    a_cal = sparse.csr_matrix((np.r_[slopes, -np.ones(n * m)], (np.r_[rows, rows], np.r_[soc_cols, z_cols])),
                              shape=(n * m, n * k + n))
    b_cal = -np.tile([a for a, _ in lines], n)
    a_ub = sparse.vstack([sparse.hstack([a_ub, sparse.csr_matrix((a_ub.shape[0], n))]), a_cal]).tocsr()
    a_eq = sparse.hstack([a_eq, sparse.csr_matrix((a_eq.shape[0], n))]).tocsr()
    return (np.r_[c, np.ones(n)], a_eq, b_eq, a_ub, np.r_[b_ub, b_cal], np.r_[lb, np.zeros(n)],
            np.r_[ub, np.full(n, np.inf)])


def solve_lp(c, a_eq, b_eq, a_ub, b_ub, lb, ub) -> np.ndarray:
    """Minimise c x subject to a_eq x = b_eq, a_ub x <= b_ub, lb <= x <= ub (HiGHS, directly when available)."""
    if _highspy is not None:
        try:
            return _solve_highspy(c, a_eq, b_eq, a_ub, b_ub, lb, ub)
        except RuntimeError:  # HiGHS occasionally ends with status "Unknown"; retry through scipy's presolve path
            pass
    res = linprog(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=np.column_stack([lb, ub]), method="highs")
    if res.status != 0:
        raise RuntimeError(f"LP failed: {res.message}")
    return res.x


_HIGHS = None


def _highs_instance():
    """One HiGHS object per process, cleared before each model: building a new one costs about as much as solving
    a C3 window. ``clear`` resets model, solver state and options, so every solve starts as from a new object."""
    global _HIGHS
    if _HIGHS is None:
        _HIGHS = _highspy.Highs()
        _HIGHS.setOptionValue("output_flag", False)
    _HIGHS.clearModel()
    return _HIGHS


def _solve_highspy(c, a_eq, b_eq, a_ub, b_ub, lb, ub) -> np.ndarray:
    """The same LP through the HiGHS Python interface, without scipy's checks (several times faster on the small
    windows of C3). Used when ``highspy`` is installed; ``tests/test_controllers.py`` compares both paths."""
    a = sparse.vstack([a_eq, a_ub]).tocsc()
    lp = _highspy.HighsLp()
    lp.num_col_, lp.num_row_ = a.shape[1], a.shape[0]
    lp.col_cost_ = c
    lp.col_lower_, lp.col_upper_ = lb, np.where(np.isinf(ub), _highspy.kHighsInf, ub)
    lp.row_lower_ = np.r_[b_eq, np.full(len(b_ub), -_highspy.kHighsInf)]
    lp.row_upper_ = np.r_[b_eq, b_ub]
    lp.a_matrix_.format_ = _highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_, lp.a_matrix_.index_, lp.a_matrix_.value_ = a.indptr, a.indices, a.data
    h = _highs_instance()
    h.passModel(lp)
    h.run()
    if h.getModelStatus() != _highspy.HighsModelStatus.kOptimal:
        raise RuntimeError(f"LP failed: {h.modelStatusToString(h.getModelStatus())}")
    return np.asarray(h.getSolution().col_value)


def perfect_foresight(
    df: pd.DataFrame,
    battery: Battery,
    site: Site,
    import_price: pd.Series,
    export_price: pd.Series,
    wear_cost_per_kwh: float = 0.0,
    lookahead_days: int = 1,
    battery_export: bool = True,
    cap_deficit: bool = True,
) -> pd.DataFrame:
    """C*: linear programme with known prices, PV and load (``battery_export=False`` forbids exporting from the
    battery, e.g. when it may charge from the grid; ``cap_deficit`` as in ``_lp_window``).

    Solved day by day over the day plus ``lookahead_days``; only the first day is kept. ``export_price`` is the
    marginal value of a kWh fed in, normally max(RCE, 0) x 1.23, which treats the deposit as fully usable.
    ``wear_cost_per_kwh`` is a flat ageing cost on discharged energy; the cycle-depth cost of PLAN.md replaces it
    in the next step.
    """
    _check_inputs(df)
    if battery.capacity_kwh <= 0:
        return no_battery(df, site)
    days = df.index.normalize().unique()
    imp_p = import_price.reindex(df.index).to_numpy(float)
    exp_p = export_price.reindex(df.index).to_numpy(float)
    if np.isnan(imp_p).any() or np.isnan(exp_p).any():
        raise ValueError("prices must cover the whole simulation index")
    day_of = df.index.normalize()
    e0 = battery.soc_initial * battery.capacity_kwh
    parts = []
    for i, day in enumerate(days):
        window_days = days[i : i + 1 + lookahead_days]
        mask = day_of.isin(window_days)
        keep = int((day_of == day).sum())
        x = _lp_window(
            df["pv_kwh"].to_numpy(float)[mask],
            df["load_kwh"].to_numpy(float)[mask],
            imp_p[mask],
            exp_p[mask],
            battery,
            site,
            e0,
            wear_cost_per_kwh,
            dis_exp_max=None if battery_export else np.zeros(int(mask.sum())),
            cap_deficit=cap_deficit,
        )[:keep]
        parts.append(x)
        e0 = float(x[-1, -1])
    out = pd.DataFrame(np.vstack(parts), index=df.index, columns=FLOW_COLUMNS)
    return out.clip(lower=0.0)


def grid_flows(flows: pd.DataFrame, net: bool = True) -> pd.DataFrame:
    """Meter view of a flow table: energy imported and exported per step (standby, if modelled, is imported). With
    ``net`` import and export within a step offset each other, as on a meter that nets per quarter-hour (review of
    2026-12-11, questions 10-11); ``net=False`` books both gross, as the results before 2026-12-11 did (until
    2026-12-13 the default came from the module switch ``NET_PER_STEP``)."""
    standby = flows["standby"] if "standby" in flows else 0.0
    imp = flows["imp"] + flows["grid_ch"] + standby
    exp = flows["pv_exp"] + flows["dis_exp"]
    if net:
        both = np.minimum(imp, exp)
        imp, exp = imp - both, exp - both
    return pd.DataFrame({"import_kwh": imp, "export_kwh": exp}, index=flows.index)


def linear_cost(flows: pd.DataFrame, import_price: pd.Series, export_price: pd.Series) -> float:
    """Objective used inside the LP, without the ageing term: import cost minus export value, PLN."""
    g = grid_flows(flows)
    return float((import_price.reindex(g.index) * g["import_kwh"]).sum()
                 - (export_price.reindex(g.index) * g["export_kwh"]).sum())
