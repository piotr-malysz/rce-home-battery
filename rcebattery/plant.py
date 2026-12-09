"""System losses of a real PV-battery installation, used to score controllers (PLAN.md, review item 11).

Controllers plan with constant efficiencies. Real systems lose more at low power and draw power in standby: the HTW
Berlin Stromspeicher-Inspektion 2026 measured standby of 4-64 W and discharge efficiency at 100 W from 66 % to 86 %
across 12 systems. A ``Device`` models that; ``controllers.greedy`` runs on it directly (C1 reacts to the battery it
has), and ``execute`` runs a planning controller's battery setpoints through it, clipping what the battery cannot
deliver and buying the rest from the grid. Every controller is thus scored on the same plant, as with ageing.

Discharge path, battery to AC: P_loss = p0 + k1 P + k2 P^2 (the Schmidt-Sauer form, also used in HTW's PerMod),
with k1 and k2 fitted to one 10 kW hybrid tested by HTW in 2026 (97.8 % at 10 kW, 90 % at 500 W, 66 % at 100 W),
then the cells at ``eta_cell_discharge``. Charge path: the constant ``eta_charge`` of the planning model. Standby:
drawn from the grid whenever the battery neither charges nor discharges in a step.

The three archetypes keep everything but p0 and standby at the planning model's values, so they isolate the two
effects HTW measured: ``best`` (86 % at 100 W, 4 W standby), ``median`` (76 %, 15 W), ``worst`` (66 %, 64 W).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import STEP_HOURS
from .controllers import FLOW_COLUMNS, Battery, Site, _check_inputs


@dataclass(frozen=True)
class Device:
    p0_w: float  # constant loss of the discharge path while discharging
    standby_w: float  # drawn from the grid while the battery is idle
    k1: float = 0.0109
    k2_per_w: float = 6.95e-7
    eta_charge: float = 0.95  # AC or PV into the cells
    eta_cell_discharge: float = 0.98
    min_discharge_w: float = 1.0  # below this the device does not discharge

    def discharge_dc_kwh(self, ac_kwh: float, hours: float = STEP_HOURS) -> float:
        """Energy taken from the cells to deliver ``ac_kwh`` evenly over ``hours``."""
        if ac_kwh <= 0:
            return 0.0
        pw = ac_kwh / hours * 1000.0
        return (pw + self.p0_w + self.k1 * pw + self.k2_per_w * pw * pw) / 1000.0 * hours / self.eta_cell_discharge

    def max_discharge_ac_kwh(self, dc_kwh: float, hours: float = STEP_HOURS) -> float:
        """Largest AC energy deliverable over ``hours`` from ``dc_kwh`` in the cells (inverse of the above)."""
        x = dc_kwh * self.eta_cell_discharge * 1000.0 / hours  # W available after the cells
        if x <= self.p0_w:
            return 0.0
        a, b, c = self.k2_per_w, 1.0 + self.k1, self.p0_w - x
        pw = (-b + math.sqrt(b * b - 4.0 * a * c)) / (2.0 * a) if a > 0 else -c / b
        return pw * hours / 1000.0 if pw >= self.min_discharge_w else 0.0

    def ac_to_deliver(self, request_kwh: float, available_dc_kwh: float, hours: float = STEP_HOURS) -> float:
        """What the device delivers when asked for ``request_kwh``."""
        if request_kwh <= 0 or request_kwh / hours * 1000.0 < self.min_discharge_w:
            return 0.0
        return min(request_kwh, self.max_discharge_ac_kwh(available_dc_kwh, hours))


DEVICES = {
    "best": Device(p0_w=15.0, standby_w=4.0),
    "median": Device(p0_w=30.0, standby_w=15.0),
    "worst": Device(p0_w=50.0, standby_w=64.0),
}


def execute(df: pd.DataFrame, plan: pd.DataFrame, battery: Battery, site: Site, device: Device) -> pd.DataFrame:
    """Run a controller's battery setpoints on a device and return the realised flows.

    Setpoints per step: PV and grid charging (``pv_ch``, ``grid_ch``) and discharging to the house and the grid
    (``dis_load``, ``dis_exp``), all AC kWh. Charging is clipped to the room in the battery, discharging to what the
    cells can deliver (house first); the house buys any shortfall, PV not stored is exported up to the export cap
    left by the battery and curtailed beyond it. Adds a ``standby`` column (kWh from the grid).
    """
    _check_inputs(df)
    pv = df["pv_kwh"].to_numpy(float)
    load = df["load_kwh"].to_numpy(float)
    req = plan[["pv_ch", "grid_ch", "dis_load", "dis_exp"]].reindex(df.index).to_numpy(float)
    n = len(df)
    out = np.zeros((n, len(FLOW_COLUMNS) + 1))
    cap_step = site.export_cap_kw * STEP_HOURS
    p_step = battery.power_kw * STEP_HOURS
    standby_step = device.standby_w / 1000.0 * STEP_HOURS
    e = battery.soc_initial * battery.capacity_kwh
    for t in range(n):
        pv_load = min(pv[t], load[t])
        surplus = pv[t] - pv_load
        deficit = load[t] - pv_load
        room = max(battery.e_max - e, 0.0) / device.eta_charge
        pv_ch = min(req[t, 0], surplus, p_step, room)
        grid_ch = min(req[t, 1], p_step - pv_ch, room - pv_ch) if site.allow_grid_charging else 0.0
        grid_ch = max(grid_ch, 0.0)
        e += (pv_ch + grid_ch) * device.eta_charge
        want_load, want_exp = min(req[t, 2], deficit), req[t, 3]
        want = min(want_load + want_exp, p_step)
        dis = device.ac_to_deliver(want, max(e - battery.e_min, 0.0))
        dis_load = min(dis, want_load)
        dis_exp = min(dis - dis_load, cap_step)
        dis = dis_load + dis_exp
        e -= device.discharge_dc_kwh(dis)
        rest = surplus - pv_ch
        pv_exp = min(rest, max(cap_step - dis_exp, 0.0))
        curt = rest - pv_exp
        imp = deficit - dis_load
        idle = (pv_ch + grid_ch) <= 1e-12 and dis <= 1e-12
        out[t] = [pv_load, pv_ch, pv_exp, curt, dis_load, dis_exp, imp, grid_ch, e,
                  standby_step if (idle and battery.capacity_kwh > 0) else 0.0]
    return pd.DataFrame(out, index=df.index, columns=[*FLOW_COLUMNS, "standby"])
