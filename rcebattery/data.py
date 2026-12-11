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
OPEN_METEO_RADIATION = ("global_tilted_irradiance", "temperature_2m")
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
    """RCE in PLN/kWh indexed by the START of each 15-minute period, Europe/Warsaw.

    Rows are placed by their order within each ``business_date``: the k-th quarter-hour of a day starts k x 15
    minutes after local midnight in absolute time. That avoids PSE's local labels, which repeat on the autumn change
    ("02a:15") and skip on the spring change. A day may not hold more rows than it has quarter-hours (92, 96 or 100).
    """
    if raw.empty:
        return pd.Series(dtype=float, name="rce")
    parts = []
    for day, g in raw.groupby("business_date", sort=True):
        midnight = pd.Timestamp(day).tz_localize(TZ)
        quarters = int(((pd.Timestamp(day) + pd.Timedelta(days=1)).tz_localize(TZ) - midnight)
                       / pd.Timedelta(minutes=15))
        if len(g) > quarters:
            raise ValueError(f"{day}: {len(g)} RCE rows for {quarters} quarter-hours")
        idx = (midnight.tz_convert("UTC") + pd.to_timedelta(np.arange(len(g)) * 15, unit="min")).tz_convert(TZ)
        if "dtime" in g:
            _check_rce_labels(day, idx, g["dtime"])
        parts.append(pd.Series(g["rce_pln"].astype(float).to_numpy() / 1000.0, index=idx))
    return pd.concat(parts).sort_index().rename("rce")


def _check_rce_labels(day, idx: pd.DatetimeIndex, dtime: pd.Series) -> None:
    """The rows are placed by position, which the API call does not guarantee (review of 2026-12-11, Q12): each row's
    ``dtime`` (end of the period, local clock; "02a" marks the repeated autumn hour) must name the wall-clock end of
    the position it is placed at. At a DST switch the end instant has two clock names, and either is accepted."""
    end = idx + pd.Timedelta(minutes=15)
    expected = end.strftime("%H:%M").to_numpy()
    actual = dtime.astype(str).str.replace("a", "", regex=False).str[11:16].to_numpy()
    switch = np.array([a.utcoffset() != b.utcoffset() for a, b in zip(idx, end)], dtype=bool)
    wrong = (expected != actual) & ~switch
    if wrong.any():
        k = int(np.flatnonzero(wrong)[0])
        raise ValueError(f"{day}: RCE row {k} is labelled {actual[k]}, its position ends at {expected[k]}")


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
    x = power_kw.index.tz_convert("UTC").as_unit("ns").asi8.astype(float)  # pandas 3 may store microseconds
    y = np.interp(mid.as_unit("ns").asi8.astype(float), x, power_kw.to_numpy(float), left=0.0, right=0.0)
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


# --- PV from observed weather (backtest period) -------------------------------------------------------------------------

def open_meteo_tilted(lat: float, lon: float, start: str, end: str, tilt: float = 35, azimuth: float = 0,
                      cache: Path = CACHE) -> pd.DataFrame:
    """Hourly plane-of-array irradiance (W/m^2) and air temperature (C) from the Open-Meteo archive, cached.

    Open-Meteo (CC BY 4.0) reports radiation as the mean over the hour BEFORE each time stamp; the returned index
    holds the START of that hour, in UTC. Temperature is an instant at the time stamp, so the hour gets the mean of
    its start and end values (``hour_mean_temperature``; review of 2026-12-11, Q16). ``azimuth`` 0 = south.
    """
    path = cache / "open-meteo" / f"{lat:.2f}_{lon:.2f}_{start}_{end}_t{tilt:g}_az{azimuth:g}.json"
    if not path.exists():
        params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end, "timezone": "UTC",
                  "hourly": ",".join(OPEN_METEO_RADIATION), "tilt": tilt, "azimuth": azimuth}
        resp = requests.get(OPEN_METEO_ARCHIVE, params=params, timeout=120)
        resp.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(resp.text)
    h = json.loads(path.read_text())["hourly"]
    end_of_hour = pd.DatetimeIndex(pd.to_datetime(h["time"])).tz_localize("UTC")
    out = pd.DataFrame({"poa_w_m2": h["global_tilted_irradiance"], "t_air_c": h["temperature_2m"]},
                       index=end_of_hour - pd.Timedelta(hours=1)).astype(float)
    return out.assign(t_air_c=hour_mean_temperature(out["t_air_c"]))


def hour_mean_temperature(t_at_end: pd.Series) -> pd.Series:
    """Hourly series indexed by hour start whose values are instants at the hour's END -> mean of the hour's start
    and end instants (the first hour keeps its end value)."""
    return ((t_at_end + t_at_end.shift(1)) / 2.0).fillna(t_at_end)


def pv_from_weather(weather: pd.DataFrame, scale: float = 1.0, gamma_per_k: float = -0.0035,
                    noct_c: float = 45.0, losses: float = 0.14) -> pd.Series:
    """Mean PV output in kW per kWp per hour from plane-of-array irradiance and air temperature.

    P = scale x G/1000 x (1 + gamma (T_cell - 25)) x (1 - losses), T_cell = T_air + G (NOCT - 20) / 800 (crystalline
    silicon, NOCT model). ``scale`` absorbs what this model leaves out (angle of incidence, spectrum, low light); it is
    fitted so that the model reproduces PVGIS on a common year (``analysis/pv_check.py``).
    """
    g = weather["poa_w_m2"].clip(lower=0.0).fillna(0.0)
    t_cell = weather["t_air_c"].ffill() + g * (noct_c - 20.0) / 800.0
    p = scale * g / 1000.0 * (1.0 + gamma_per_k * (t_cell - 25.0)) * (1.0 - losses)
    return p.clip(lower=0.0).rename("pv_kw_per_kwp")


def hold_steps(hourly_mean_kw: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Energy per step (kWh) from hourly mean power indexed by hour start: each step takes its hour's mean."""
    hour = index.tz_convert("UTC").floor("h")
    values = hourly_mean_kw.reindex(hour).to_numpy(float)
    return pd.Series(np.nan_to_num(values) * STEP_HOURS, index=index, name="kwh")


# --- Load profiles moved onto another calendar ----------------------------------------------------------------------

def map_profiles(load: pd.DataFrame, index: pd.DatetimeIndex, source_tz: str = "Europe/Berlin") -> pd.DataFrame:
    """Place recorded daily load profiles onto the days of ``index`` (tz-aware steps of 15 minutes).

    Each target day takes the recorded day with the same weekday that is closest in day of year (circularly), and
    each step takes the value recorded at the same LOCAL clock time, so daily routines stay at their clock hours
    across daylight saving. The source is read in ``source_tz`` local time (HTW Berlin: Europe/Berlin). On the
    autumn change the repeated hour reuses the first; public holidays are not matched.
    """
    local = load.index.tz_convert(source_tz)
    src = load.copy()
    src["date"] = local.date
    src["minute"] = local.hour * 60 + local.minute
    src = src.drop_duplicates(["date", "minute"])
    by_day = {d: g.set_index("minute").drop(columns="date") for d, g in src.groupby("date")}
    days = pd.DatetimeIndex(sorted(by_day))
    src_doy, src_wd = days.dayofyear.to_numpy(), days.weekday.to_numpy()

    tgt_local = index.tz_convert(index.tz)
    tgt_date = pd.DatetimeIndex(tgt_local.date)
    tgt_minute = tgt_local.hour * 60 + tgt_local.minute
    out = np.zeros((len(index), load.shape[1]))
    for d in tgt_date.unique():
        same = np.flatnonzero(src_wd == d.weekday())
        gap = np.abs(src_doy[same] - d.dayofyear)
        gap = np.minimum(gap, 366 - gap)
        pick = days[same[np.argmin(gap)]].date()
        prof = by_day[pick].reindex(range(0, 1440, 15)).ffill().bfill()
        rows = np.flatnonzero(tgt_date == d)
        out[rows] = prof.loc[tgt_minute[rows]].to_numpy()
    return pd.DataFrame(out, index=index, columns=load.columns)
