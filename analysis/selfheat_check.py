"""Exploratory check (2026-12-09; run from the repo root with PYTHONPATH=.). Does pack self-heating matter for ageing? Lumped (0-D) thermal model on the C1 power path, fed to BLAST-Lite."""
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery.ageing import blast_life, life_at
from rcebattery.controllers import Battery, Site, greedy
from rcebattery.data import htw_households, pvgis_hourly, to_steps

load = htw_households(Path("data/htw/csv_1min.zip"), cache=Path("data"))
pv = to_steps(pvgis_hourly(52.23, 21.01, 2010, cache=Path("data")), load.index)
col = "h28"
kwp = round(1.5 * load[col].sum() / 1000, 1)
cap = kwp
df = pd.DataFrame({"pv_kwh": pv.to_numpy() * kwp, "load_kwh": load[col].to_numpy()}, index=load.index)
f = greedy(df, Battery(capacity_kwh=cap, power_kw=0.5 * cap, soc_initial=0.05), Site(export_cap_kw=kwp))
p_cell_kw = (f["pv_ch"] + f["grid_ch"] + f["dis_load"] + f["dis_exp"]).to_numpy() / 0.25  # power through the cells
soc = np.r_[0.05, f["soc"].to_numpy() / cap]
dt = 900.0
C = 11e3 * cap                              # J/K: ~10 kg per kWh of LFP pack, cp ~ 1.1 kJ/(kg K)
hA = 8.0 * (cap / 10.0) ** (2 / 3)          # W/K: natural convection, ~1.6 m2 cabinet for 10 kWh at h ~ 5 W/(m2 K)
tau_h = C / hA / 3600
print(f"{col}: {cap} kWh, C = {C/1e3:.0f} kJ/K, hA = {hA:.1f} W/K, time constant {tau_h:.1f} h, "
      f"peak cell power {p_cell_kw.max():.1f} kW, mean {p_cell_kw.mean():.2f} kW")
for loss_share in (0.025, 0.06):            # cell loss per direction; HTW 2026: battery round trip 87.9-97.1 %
    q = loss_share * p_cell_kw * 1000      # W
    a = np.exp(-dt / (C / hA))
    rise = np.zeros(q.size)
    for i in range(1, q.size):
        rise[i] = rise[i - 1] * a + (q[i] / hA) * (1 - a)
    T = 20.0 + np.r_[0.0, rise]
    base = life_at(blast_life(soc, dt, 20.0, 10, "lfp_sony_murata"), 10)["fade"]
    heat = life_at(blast_life(soc, dt, T, 10, "lfp_sony_murata"), 10)["fade"]
    base2 = life_at(blast_life(soc, dt, 20.0, 10, "lfp_250ah"), 10)["fade"]
    heat2 = life_at(blast_life(soc, dt, T, 10, "lfp_250ah"), 10)["fade"]
    print(f"cell loss {loss_share:.1%}/direction: mean rise {rise.mean():.2f} K, 99th pct {np.percentile(rise, 99):.1f} K, "
          f"max {rise.max():.1f} K | 10-y fade Sony {100*base:.2f} -> {100*heat:.2f} pp ({heat/base-1:+.1%}), "
          f"250Ah {100*base2:.2f} -> {100*heat2:.2f} pp ({heat2/base2-1:+.1%})")
# for scale: what a 5 K error in the assumed room temperature does
for T0 in (15.0, 25.0):
    s = life_at(blast_life(soc, dt, T0, 10, "lfp_sony_murata"), 10)["fade"]
    print(f"room {T0:.0f} C instead of 20: Sony 10-y fade {100*s:.2f} pp ({s/base-1:+.1%})")
