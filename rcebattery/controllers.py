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
) -> np.ndarray:
    """Solve one window. Variables per step, in FLOW_COLUMNS order."""
    n = len(pv)
    k = len(FLOW_COLUMNS)
    PV_LOAD, PV_CH, PV_EXP, CURT, DIS_LOAD, DIS_EXP, IMP, GRID_CH, SOC = range(k)

    def v(t: int, j: int) -> int:
        return t * k + j

    c = np.zeros(n * k)
    for t in range(n):
        c[v(t, IMP)] = import_price[t]
        c[v(t, GRID_CH)] = import_price[t]
        c[v(t, PV_EXP)] = -export_price[t]
        c[v(t, DIS_EXP)] = -export_price[t] + wear_cost_per_kwh
        c[v(t, DIS_LOAD)] = wear_cost_per_kwh

    rows, cols, vals = [], [], []
    b_eq = np.zeros(3 * n)
    r = 0
    for t in range(n):
        for j in (PV_LOAD, PV_CH, PV_EXP, CURT):  # PV split
            rows.append(r), cols.append(v(t, j)), vals.append(1.0)
        b_eq[r] = pv[t]
        r += 1
        for j in (PV_LOAD, DIS_LOAD, IMP):  # house balance
            rows.append(r), cols.append(v(t, j)), vals.append(1.0)
        b_eq[r] = load[t]
        r += 1
        rows.append(r), cols.append(v(t, SOC)), vals.append(1.0)  # storage balance
        if t > 0:
            rows.append(r), cols.append(v(t - 1, SOC)), vals.append(-1.0)
        else:
            b_eq[r] = e0
        for j in (PV_CH, GRID_CH):
            rows.append(r), cols.append(v(t, j)), vals.append(-battery.eta_charge)
        for j in (DIS_LOAD, DIS_EXP):
            rows.append(r), cols.append(v(t, j)), vals.append(1.0 / battery.eta_discharge)
        r += 1
    a_eq = sparse.csr_matrix((vals, (rows, cols)), shape=(3 * n, n * k))

    # Physics at the meter: PV serves the house first, so pv_load is fixed at min(pv, load). The battery also serves
    # the house first; within a step it can still alternate between full discharge and rest, which lets it export
    # while the house imports in part of the step. The convex hull of that is d * dis_exp <= (P - d) * dis_load,
    # with d the house deficit and P the battery's energy per step (no export once d >= P).
    deficit = load - np.minimum(pv, load)
    p_bat = battery.power_kw * STEP_HOURS
    rows, cols, vals = [], [], []
    b_ub = np.zeros(4 * n)
    r = 0
    for t in range(n):
        for j, lim in (((PV_EXP, DIS_EXP), site.export_cap_kw), ((PV_CH, GRID_CH), battery.power_kw),
                       ((DIS_LOAD, DIS_EXP), battery.power_kw)):
            for jj in j:
                rows.append(r), cols.append(v(t, jj)), vals.append(1.0)
            b_ub[r] = lim * STEP_HOURS
            r += 1
        rows.append(r), cols.append(v(t, DIS_EXP)), vals.append(deficit[t])
        rows.append(r), cols.append(v(t, DIS_LOAD)), vals.append(-(p_bat - deficit[t]))
        r += 1
    a_ub = sparse.csr_matrix((vals, (rows, cols)), shape=(4 * n, n * k))

    bounds = []
    for t in range(n):
        for j in range(k):
            if j == SOC:
                bounds.append((battery.e_min, battery.e_max))
            elif j == GRID_CH and not site.allow_grid_charging:
                bounds.append((0.0, 0.0))
            elif j == PV_LOAD:
                bounds.append((min(pv[t], load[t]),) * 2)
            else:
                bounds.append((0.0, None))
    res = linprog(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if res.status != 0:
        raise RuntimeError(f"LP failed: {res.message}")
    return res.x.reshape(n, k)


def perfect_foresight(
    df: pd.DataFrame,
    battery: Battery,
    site: Site,
    import_price: pd.Series,
    export_price: pd.Series,
    wear_cost_per_kwh: float = 0.0,
    lookahead_days: int = 1,
) -> pd.DataFrame:
    """C*: linear programme with known prices, PV and load.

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
        )[:keep]
        parts.append(x)
        e0 = float(x[-1, -1])
    out = pd.DataFrame(np.vstack(parts), index=df.index, columns=FLOW_COLUMNS)
    return out.clip(lower=0.0)


def grid_flows(flows: pd.DataFrame) -> pd.DataFrame:
    """Meter view of a flow table: energy imported and exported per step (standby, if modelled, is imported)."""
    standby = flows["standby"] if "standby" in flows else 0.0
    return pd.DataFrame(
        {"import_kwh": flows["imp"] + flows["grid_ch"] + standby, "export_kwh": flows["pv_exp"] + flows["dis_exp"]},
        index=flows.index,
    )


def linear_cost(flows: pd.DataFrame, import_price: pd.Series, export_price: pd.Series) -> float:
    """Objective used inside the LP, without the ageing term: import cost minus export value, PLN."""
    g = grid_flows(flows)
    return float((import_price.reindex(g.index) * g["import_kwh"]).sum()
                 - (export_price.reindex(g.index) * g["export_kwh"]).sum())
