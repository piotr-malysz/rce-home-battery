"""Exploratory check (2026-12-09, before any backtest; run from the repo root with PYTHONPATH=.): levelised cost of storage (LCOS) of a home battery under C1 vs the value of a kWh shifted."""
from pathlib import Path

import pandas as pd

from rcebattery.controllers import Battery, Site, greedy
from rcebattery.data import htw_households, pvgis_hourly, to_steps
from rcebattery.evaluate import pme2_eligible

load = htw_households(Path("data/htw/csv_1min.zip"), cache=Path("data"))
pv = to_steps(pvgis_hourly(52.23, 21.01, 2010, cache=Path("data")), load.index)
rows = []
for col in load.columns:
    kwp = round(1.5 * load[col].sum() / 1000, 1)
    df = pd.DataFrame({"pv_kwh": pv.to_numpy() * kwp, "load_kwh": load[col].to_numpy()}, index=load.index)
    for cap in (kwp, 10.0):
        f = greedy(df, Battery(capacity_kwh=cap, power_kw=0.5 * cap, soc_initial=0.05), Site(export_cap_kw=kwp))
        rows.append({"h": col, "sizing": "1 kWh per kWp" if cap == kwp else "10 kWh (PME2 floor)", "cap": cap,
                     "kwp": kwp, "delivered_kwh": (f["dis_load"] + f["dis_exp"]).sum(),
                     "pme2": pme2_eligible(cap, kwp)})  # second review, point 18: only where PME2 applies
d = pd.DataFrame(rows)
d["kwh_per_kwh_cap"] = d["delivered_kwh"] / d["cap"]
print(d.groupby("sizing")[["cap", "delivered_kwh", "kwh_per_kwh_cap"]].median().round(1).to_string())

def lcos(capex_per_kwh, kwh_per_kwh_cap_y1, years, fade_pp, r=0.05, subsidy=True):
    sub = min(0.30 * capex_per_kwh, 800.0) if subsidy else 0.0  # PME2: lowest of 30 %, 800 PLN/kWh (16k cap not binding at 10 kWh)
    disc = sum(kwh_per_kwh_cap_y1 * max(1 - fade_pp / 100 * (t - 0.5), 0) / (1 + r) ** t for t in range(1, years + 1))
    return (capex_per_kwh - sub) / disc

print("\nLCOS, PLN per kWh delivered (capital only; add charging opportunity cost ~0.1-0.3)")
out = []
print("\nShare of households eligible for PME2 per sizing:", d.groupby("sizing")["pme2"].mean().round(2).to_dict())
for sizing, g in d.groupby("sizing"):
    for capex in (1500, 2000, 2500, 3000):
        for years in (10, 15):
            for fade in (1.0, 2.5):  # per household, then the median; the subsidy only where the household is eligible
                sub = [lcos(capex, y, years, fade, subsidy=e) for y, e in zip(g["kwh_per_kwh_cap"], g["pme2"])]
                raw = [lcos(capex, y, years, fade, subsidy=False) for y in g["kwh_per_kwh_cap"]]
                out.append({"sizing": sizing, "capex PLN/kWh": capex, "years": years, "fade pp/yr": fade,
                            "LCOS subsidised": pd.Series(sub).median(), "LCOS no subsidy": pd.Series(raw).median()})
o = pd.DataFrame(out)
print(o.pivot_table(index=["sizing", "capex PLN/kWh"], columns=["years", "fade pp/yr"], values="LCOS subsidised").round(2).to_string())
print(o.pivot_table(index=["sizing", "capex PLN/kWh"], columns=["years", "fade pp/yr"], values="LCOS no subsidy").round(2).to_string())
