"""PV from Open-Meteo weather against PVGIS on a common year (2010, Warsaw): timing, correlation and the scale factor
used by ``data.pv_from_weather`` in the backtest. Run from the repo root with PYTHONPATH=."""

from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery.data import open_meteo_tilted, pv_from_weather, pvgis_hourly

LAT, LON = 52.23, 21.01
pvgis = pvgis_hourly(LAT, LON, 2010, cache=Path("data"))  # instants at minute 10 of each UTC hour, kW per kWp
weather = open_meteo_tilted(LAT, LON, "2010-01-01", "2010-12-31", cache=Path("data"))
om = pv_from_weather(weather)  # hourly means, index = hour start (UTC)
mid = om.index + pd.Timedelta(minutes=30)
x = pvgis.index.asi8.astype(float)
ref = pd.Series(np.interp(mid.asi8.astype(float), x, pvgis.to_numpy()), index=om.index)  # PVGIS at hour midpoints
for lag in (-1, 0, 1):
    print(f"lag {lag:+d} h: hourly correlation {om.shift(lag).corr(ref):.3f}")
scale = ref.sum() / om.sum()
print(f"annual kWh/kWp: PVGIS {pvgis.sum():.0f}, Open-Meteo model {om.sum():.0f}; scale = {scale:.3f}")
daily = pd.DataFrame({"pvgis": ref, "om": om * scale}).resample("D").sum()
print(f"daily correlation {daily.corr().iloc[0, 1]:.3f}; monthly ratio OM/PVGIS:")
m = pd.DataFrame({"pvgis": ref, "om": om * scale}).resample("MS").sum()
print((m["om"] / m["pvgis"]).round(2).to_string())
