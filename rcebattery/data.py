"""Public data, downloaded at run time and cached per day.

PSE API v2 (https://api.raporty.pse.pl/api):
- ``rce-pln``: RCE in PLN/MWh, one record per 15 minutes, ``dtime`` marks the END of the period;
- ``his-wlk-cal``: fundamental data of the power system (``pv``, ``wi`` = wind), filtered by ``doba``.
No licence is stated for these data: they are not redistributed with the repository (PLAN.md, "Data").

Open-Meteo archive API: historical weather under CC BY 4.0, used for PV and temperature inputs.

Every cached file keeps the time it was retrieved, so a backtest can tell what was known when.

Ageing field check only (``rcebattery.fieldcheck``):
- PVGIS ``seriescalc`` (JRC, European Commission): hourly PV output of 1 kWp; reuse is allowed with attribution.
- HTW Berlin household load profiles (Tjaden et al. 2015): 74 households, one year at 1-minute resolution, active
  power per phase in W. Download ``csv_1min.zip`` from https://cloud.htw-berlin.de/s/wLEKCqpAniw4TpQ (the
  password is given on the dataset page). The readme states the licence as "CC-BY-NV-4.0"; the profiles are not
  redistributed here.
"""

from __future__ import annotations

import datetime as dt
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from . import STEP_HOURS

PSE_API = "https://api.raporty.pse.pl/api"
OPEN_METEO_ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
PVGIS_API = "https://re.jrc.ec.europa.eu/api/v5_3/seriescalc"
TZ = "Europe/Warsaw"
HTW_TZ = "Etc/GMT-1"  # HTW stamps are winter time all year, GMT+1 (the POSIX name inverts the sign)
CACHE = Path("data")


def _get_all(url: str, params: dict | None, timeout: float = 60.0) -> list[dict]:
    """Follow OData paging (``nextLink``) and return all records."""
    records: list[dict] = []
    while url:
        resp = requests.get(url, params=params, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        records.extend(payload.get("value", []))
        url = payload.get("nextLink") or payload.get("@odata.nextLink")
        params = None  # the next link already carries the query
    return records


def _days(start: str, end: str) -> list[dt.date]:
    return list(pd.date_range(start, end, freq="D").date)


def _pse_day(report: str, select: str, date_field: str, day: dt.date, cache: Path) -> pd.DataFrame:
    path = cache / "pse" / report / f"{day.isoformat()}.csv"
    if path.exists():
        return pd.read_csv(path)
    params = {"$select": select, "$filter": f"{date_field} eq '{day.isoformat()}'"}
    frame = pd.DataFrame(_get_all(f"{PSE_API}/{report}", params))
    frame["retrieved_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return frame


def parse_rce(raw: pd.DataFrame) -> pd.Series:
    """RCE in PLN/kWh indexed by the START of each 15-minute period, Europe/Warsaw."""
    if raw.empty:
        return pd.Series(dtype=float, name="rce")
    end = pd.to_datetime(raw["dtime"])
    start = (end - pd.Timedelta(minutes=15)).dt.tz_localize(TZ, ambiguous="infer", nonexistent="shift_forward")
    s = pd.Series(raw["rce_pln"].astype(float).to_numpy() / 1000.0, index=pd.DatetimeIndex(start), name="rce")
    return s.sort_index()


def rce(start: str, end: str, cache: Path = CACHE) -> pd.Series:
    """Quarter-hour RCE (PLN/kWh) for business dates ``start`` to ``end`` inclusive."""
    frames = [_pse_day("rce-pln", "dtime,period,rce_pln,business_date", "business_date", d, cache)
              for d in _days(start, end)]
    return parse_rce(pd.concat(frames, ignore_index=True))


def kse_fundamentals(start: str, end: str, cache: Path = CACHE) -> pd.DataFrame:
    """National PV and wind output (MW) per period."""
    frames = [_pse_day("his-wlk-cal", "dtime,period,pv,wi", "doba", d, cache) for d in _days(start, end)]
    raw = pd.concat(frames, ignore_index=True)
    end_t = pd.to_datetime(raw["dtime"])
    idx = pd.DatetimeIndex((end_t - pd.Timedelta(minutes=15)).dt.tz_localize(TZ, ambiguous="infer",
                                                                              nonexistent="shift_forward"))
    return pd.DataFrame({"pv_mw": raw["pv"].astype(float).to_numpy(), "wind_mw": raw["wi"].astype(float).to_numpy()},
                        index=idx).sort_index()


def weather_archive(lat: float, lon: float, start: str, end: str,
                    hourly: tuple[str, ...] = ("temperature_2m", "shortwave_radiation")) -> pd.DataFrame:
    """Hourly reanalysis weather from Open-Meteo (CC BY 4.0). For walk-forward work use archived forecast runs
    instead, so that inputs are those known at decision time."""
    params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
              "hourly": ",".join(hourly), "timezone": TZ}
    resp = requests.get(OPEN_METEO_ARCHIVE, params=params, timeout=60)
    resp.raise_for_status()
    h = resp.json()["hourly"]
    idx = pd.DatetimeIndex(pd.to_datetime(h.pop("time"))).tz_localize(TZ, ambiguous="infer",
                                                                    nonexistent="shift_forward")
    return pd.DataFrame(h, index=idx)


def parse_pvgis(payload: dict) -> pd.Series:
    """PV power in kW per kWp at the instants PVGIS stamps, in UTC.

    PVGIS-SARAH values are estimates at the time of the satellite image (minute 10 of each UTC hour), not means over
    the hour: averaged over a summer, output at 06:10 and 15:10 UTC is the same in Warsaw, symmetric about solar
    noon near 10:40 UTC. ``to_steps`` therefore interpolates between stamps instead of holding a value over its hour.
    """
    rows = payload["outputs"]["hourly"]
    idx = pd.to_datetime([r["time"] for r in rows], format="%Y%m%d:%H%M", utc=True)
    return pd.Series([float(r["P"]) / 1000.0 for r in rows], index=idx, name="pv_kw_per_kwp")


def pvgis_hourly(lat: float, lon: float, year: int, angle: float = 35, aspect: float = 0, loss: float = 14,
                 cache: Path = CACHE) -> pd.Series:
    """Hourly PV output of 1 kWp (crystalline silicon, fixed mount; ``aspect`` 0 = south) from PVGIS, cached."""
    path = cache / "pvgis" / f"{lat:.2f}_{lon:.2f}_{year}_a{angle:g}_az{aspect:g}_l{loss:g}.json"
    if not path.exists():
        params = {"lat": lat, "lon": lon, "startyear": year, "endyear": year, "pvcalculation": 1, "peakpower": 1,
                  "loss": loss, "angle": angle, "aspect": aspect, "outputformat": "json"}
        resp = requests.get(PVGIS_API, params=params, timeout=120)
        resp.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(resp.text)
    return parse_pvgis(json.loads(path.read_text()))


def to_steps(power_kw: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Energy per step (kWh) from instantaneous power samples, interpolated linearly to each step's midpoint.

    ``index`` holds the step starts (tz-aware). Steps outside the sampled span get zero.
    """
    mid = (index + pd.Timedelta(hours=STEP_HOURS / 2)).tz_convert("UTC")
    x = power_kw.index.tz_convert("UTC").asi8.astype(float)
    y = np.interp(mid.asi8.astype(float), x, power_kw.to_numpy(float), left=0.0, right=0.0)
    return pd.Series(np.clip(y, 0.0, None) * STEP_HOURS, index=index, name="kwh")


def htw_households(zip_path: Path, cache: Path = CACHE) -> pd.DataFrame:
    """HTW Berlin households: active power summed over the three phases, as kWh per 15 minutes.

    Columns ``h01`` ... ``h74``; the index holds the step starts in GMT+1 (``HTW_TZ``), year 2010. The minute series
    has no gaps, so the time axis is rebuilt from its length (the datenum file is stored at too low a precision).
    """
    out = cache / "htw" / "htw_15min_kwh.csv.gz"
    if out.exists():
        frame = pd.read_csv(out, index_col=0)
        frame.index = pd.DatetimeIndex(pd.to_datetime(frame.index, utc=True)).tz_convert(HTW_TZ)
        return frame
    total = None
    with zipfile.ZipFile(zip_path) as zf:
        for name in ("PL1.csv", "PL2.csv", "PL3.csv"):
            with zf.open(name) as fh:
                phase = pd.read_csv(fh, header=None, dtype="float64").dropna(axis=1, how="all").to_numpy()
            total = phase if total is None else total + phase
    idx = pd.date_range("2010-01-01", periods=total.shape[0], freq="min", tz=HTW_TZ)
    watts = pd.DataFrame(total, index=idx, columns=[f"h{i:02d}" for i in range(1, total.shape[1] + 1)])
    frame = watts.resample("15min").mean() * STEP_HOURS / 1000.0
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(out, float_format="%.6f")
    return frame
