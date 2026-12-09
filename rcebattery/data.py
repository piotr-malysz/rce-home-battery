"""Public data, downloaded at run time and cached per day.

PSE API v2 (https://api.raporty.pse.pl/api):
- ``rce-pln``: RCE in PLN/MWh, one record per 15 minutes, ``dtime`` marks the END of the period;
- ``his-wlk-cal``: fundamental data of the power system (``pv``, ``wi`` = wind), filtered by ``doba``.
No licence is stated for these data: they are not redistributed with the repository (PLAN.md, "Data").

Open-Meteo archive API: historical weather under CC BY 4.0, used for PV and temperature inputs.

Every cached file keeps the time it was retrieved, so a backtest can tell what was known when.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pandas as pd
import requests

PSE_API = "https://api.raporty.pse.pl/api"
OPEN_METEO_ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
TZ = "Europe/Warsaw"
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
