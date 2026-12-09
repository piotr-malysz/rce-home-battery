"""Exploratory check (2026-12-09, before any backtest; run from the repo root with PYTHONPATH=.).

Part-load discharge losses and standby (``rcebattery.plant.DEVICES``) against constant efficiencies: how much of the
battery's saving under C1 do they take, on the 74 HTW households with PVGIS PV for Warsaw? Prices are round
assumptions for orientation: import 1.00 PLN/kWh, export value 0.25 or 0.10 PLN/kWh.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery.controllers import Battery, Site, greedy, grid_flows
from rcebattery.data import htw_households, pvgis_hourly, to_steps
from rcebattery.plant import DEVICES

load = htw_households(Path("data/htw/csv_1min.zip"), cache=Path("data"))
pv = to_steps(pvgis_hourly(52.23, 21.01, 2010, cache=Path("data")), load.index)

rows = []
for col in load.columns:
    kwp = round(1.5 * load[col].sum() / 1000, 1)
    df = pd.DataFrame({"pv_kwh": pv.to_numpy() * kwp, "load_kwh": load[col].to_numpy()}, index=load.index)
    battery, site = Battery(capacity_kwh=kwp, power_kw=0.5 * kwp, soc_initial=0.05), Site(export_cap_kw=kwp)
    imp0 = np.maximum(df["load_kwh"] - df["pv_kwh"], 0).sum()
    exp0 = np.maximum(df["pv_kwh"] - df["load_kwh"], 0).sum()
    for name in ("constant", *DEVICES):
        g = grid_flows(greedy(df, battery, site, None if name == "constant" else DEVICES[name]))
        rows.append({"h": col, "device": name, "d_import": imp0 - g["import_kwh"].sum(),
                     "d_export": exp0 - g["export_kwh"].sum()})
r = pd.DataFrame(rows)
for p_imp, p_exp in [(1.0, 0.25), (1.0, 0.10)]:
    r["saving"] = p_imp * r["d_import"] - p_exp * r["d_export"]
    base = r[r["device"] == "constant"].set_index("h")["saving"]
    r["vs_constant"] = r["saving"] / r["h"].map(base) - 1
    print(f"\nimport {p_imp} PLN/kWh, export value {p_exp} PLN/kWh")
    print(r.groupby("device", sort=False).agg(saving_pln_med=("saving", "median"),
                                              vs_constant_med=("vs_constant", "median"),
                                              vs_constant_min=("vs_constant", "min"),
                                              import_cut_kwh=("d_import", "median")).round(3).to_string())
