"""Exploratory check (2026-12-09, before any backtest; run from the repo root with PYTHONPATH=.): part-load inverter losses (Schmidt-Sauer form) and standby vs constant efficiencies, C1 on HTW."""
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery.data import htw_households, pvgis_hourly, to_steps

load = htw_households(Path("data/htw/csv_1min.zip"), cache=Path("data"))
pv = to_steps(pvgis_hourly(52.23, 21.01, 2010, cache=Path("data")), load.index).to_numpy()
DT = 0.25
K1, K2 = 0.0109, 6.95e-7  # fitted to HTW 2026 figures for one 10 kW hybrid: 97.8 % at 10 kW, 90 % at 500 W, 66 % at 100 W
VARIANTS = {  # p0 [W] constant loss while discharging; standby [W] while idle, drawn from the grid
    "constant 0.95/0.95, no standby": None,
    "best (86 % at 100 W, 4 W standby)": (15.0, 4.0),
    "median (76 % at 100 W, 15 W standby)": (30.0, 15.0),
    "worst named (66 % at 100 W, 64 W standby)": (50.0, 64.0),
}

def run(load_kwh, pv_kwh, cap, pmax_kw, variant, eta_ch=0.95, eta_bat_dis=0.98, soc_min=0.05):
    e, emin, emax = soc_min * cap, soc_min * cap, cap
    imp = exp = deliv = 0.0
    for ld, p in zip(load_kwh, pv_kwh):
        s = p - ld
        if s > 0:
            ch = min(s, pmax_kw * DT, max(emax - e, 0) / eta_ch)
            e += ch * eta_ch
            exp += s - ch
            idle = ch <= 1e-9
        else:
            need = -s
            if variant is None:
                dis = min(need, pmax_kw * DT, max(e - emin, 0) * 0.95)
                e -= dis / 0.95 if dis else 0.0
            else:
                p0, _ = variant
                pac = min(need / DT, pmax_kw) * 1000.0  # W
                def dc_kwh(pw):
                    return (pw + p0 + K1 * pw + K2 * pw * pw) / 1000.0 * DT / eta_bat_dis
                avail = max(e - emin, 0.0)
                if pac > 0 and dc_kwh(pac) > avail:  # scale down to what is left
                    lo, hi = 0.0, pac
                    for _ in range(30):
                        mid = 0.5 * (lo + hi)
                        lo, hi = (mid, hi) if dc_kwh(mid) <= avail else (lo, mid)
                    pac = lo
                dis = pac / 1000.0 * DT if pac > 1.0 else 0.0
                if dis:
                    e -= dc_kwh(pac)
            imp += need - dis
            deliv += dis
            idle = dis <= 1e-9
        if variant is not None and idle:
            imp += variant[1] / 1000.0 * DT
    return imp, exp, deliv

rows = []
for col in load.columns:
    ld = load[col].to_numpy()
    kwp = round(1.5 * ld.sum() / 1000, 1)
    cap = kwp
    pvk = pv * kwp
    imp0 = np.maximum(ld - pvk, 0).sum()
    exp0 = np.maximum(pvk - ld, 0).sum()
    for name, v in VARIANTS.items():
        imp, exp, deliv = run(ld, pvk, cap, 0.5 * cap, v)
        rows.append({"h": col, "variant": name, "d_import": imp0 - imp, "d_export": exp0 - exp, "delivered": deliv, "cap": cap})
r = pd.DataFrame(rows)
for p_imp, p_exp in [(1.0, 0.25), (1.0, 0.10)]:
    r["saving"] = p_imp * r["d_import"] - p_exp * r["d_export"]
    base = r[r.variant.str.startswith("constant")].set_index("h")["saving"]
    r["vs_base"] = r["saving"] / r["h"].map(base) - 1
    print(f"\nimport {p_imp} PLN/kWh, export value {p_exp} PLN/kWh")
    print(r.groupby("variant", sort=False).agg(saving_pln_med=("saving", "median"), vs_constant_med=("vs_base", "median"),
          vs_constant_min=("vs_base", "min"), import_cut_kwh=("d_import", "median"), export_cut_kwh=("d_export", "median")).round(3).to_string())
