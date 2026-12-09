import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from rcebattery import fieldcheck
from rcebattery.ageing import blast_life, life_at, wear_cost_per_kwh
from rcebattery.cli import synthetic
from rcebattery.data import htw_households, parse_pvgis, to_steps

DAY = 96  # quarter-hours


def daily_cycle(days: int = 14, low: float = 0.1, high: float = 0.9) -> np.ndarray:
    one = np.r_[np.full(36, low), np.linspace(low, high, 24), np.full(20, high), np.linspace(high, low, 16)]
    return np.tile(one, days)


@pytest.mark.parametrize("model", ["lfp_250ah", "lfp_sony_murata"])
def test_constant_soc_ages_only_by_calendar(model):
    life = blast_life(np.full(14 * DAY, 0.5), 900.0, 20.0, 1.0, model)
    one = life_at(life, 1.0)
    assert one["efc"] == pytest.approx(0.0, abs=1e-9)
    assert one["cycle_fade"] == pytest.approx(0.0, abs=1e-8)
    assert one["calendar_fade"] > 0
    assert one["fade"] == pytest.approx(one["calendar_fade"])


@pytest.mark.parametrize("model", ["lfp_250ah", "lfp_sony_murata"])
def test_heat_and_cycling_add_fade(model):
    cold = life_at(blast_life(np.full(14 * DAY, 0.5), 900.0, 15.0, 1.0, model), 1.0)["fade"]
    warm = life_at(blast_life(np.full(14 * DAY, 0.5), 900.0, 35.0, 1.0, model), 1.0)["fade"]
    cycled = life_at(blast_life(daily_cycle(), 900.0, 15.0, 1.0, model), 1.0)
    assert warm > cold
    assert cycled["cycle_fade"] > 0
    assert cycled["efc"] == pytest.approx(365 * 0.8, rel=0.05)  # 0.8 of capacity in and out once a day


def test_degradation_scalar_raises_fade_at_most_proportionally():
    soc = daily_cycle()
    base = life_at(blast_life(soc, 900.0, 20.0, 2.0, "lfp_250ah", 1.0), 2.0)["fade"]
    double = life_at(blast_life(soc, 900.0, 20.0, 2.0, "lfp_250ah", 2.0), 2.0)["fade"]
    assert 1.3 * base < double <= 2.0 * base + 1e-9


def test_life_at_refuses_to_extrapolate():
    life = blast_life(daily_cycle(), 900.0, 20.0, 1.0)
    with pytest.raises(ValueError):
        life_at(life, 3.0)


def test_wear_cost_arithmetic():
    # 1000 PLN/kWh, 0.01 % of capacity lost per EFC, write-off at 20 %, 95 % discharge efficiency
    assert wear_cost_per_kwh(1000.0, 1e-4) == pytest.approx(1000 * 1e-4 / 0.2 / 0.95)
    assert wear_cost_per_kwh(2000.0, 1e-4) == pytest.approx(2 * wear_cost_per_kwh(1000.0, 1e-4))


def test_pvgis_samples_are_interpolated_to_step_midpoints():
    payload = {"outputs": {"hourly": [{"time": "20100601:1010", "P": 1000.0}, {"time": "20100601:1110", "P": 2000.0}]}}
    p = parse_pvgis(payload)
    assert str(p.index.tz) == "UTC" and p.iloc[0] == 1.0
    idx = pd.date_range("2010-06-01 11:15", periods=5, freq="15min", tz="Etc/GMT-1")  # 10:15-11:30 UTC
    e = to_steps(p, idx)
    assert e.iloc[0] == pytest.approx((1.0 + 12.5 / 60.0) * 0.25)  # midpoint 10:22:30 UTC
    assert e.iloc[3] == pytest.approx((1.0 + 57.5 / 60.0) * 0.25)  # midpoint 11:07:30 UTC
    assert e.iloc[4] == pytest.approx(0.0)  # midpoint 11:22:30 UTC lies after the last sample


def test_htw_loader_sums_phases_and_converts_to_quarter_hour_energy(tmp_path):
    rows = 30  # 30 minutes, two households, trailing comma as in the original files
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, watts in (("PL1.csv", 100), ("PL2.csv", 200), ("PL3.csv", 300)):
            zf.writestr(name, "".join(f"{watts},{2 * watts},\n" for _ in range(rows)))
    path = tmp_path / "csv_1min.zip"
    path.write_bytes(buf.getvalue())
    load = htw_households(path, cache=tmp_path)
    assert list(load.columns) == ["h01", "h02"] and len(load) == 2
    assert str(load.index.tz) == "Etc/GMT-1" and load.index[0].hour == 0
    assert load["h01"].iloc[0] == pytest.approx(600 * 0.25 / 1000)  # 600 W for 15 minutes
    again = htw_households(tmp_path / "missing.zip", cache=tmp_path)  # served from the cache
    pd.testing.assert_frame_equal(again, load, check_freq=False)


def test_fieldcheck_household_and_calibration_on_synthetic_fortnight():
    df = synthetic(days=14)
    pv_per_kwp = df["pv_kwh"] / 8.0
    sizing = fieldcheck.Sizing(kwp_per_mwh=1.5 * 365 / 14)  # the fortnight stands in for a year
    soc, rise, stats = fieldcheck.household_path(df["load_kwh"], pv_per_kwp, sizing)
    assert rise.shape == soc.shape and rise[0] == 0.0 and rise.max() > 0
    assert soc.min() >= 0.05 - 1e-9 and soc.max() <= 1.0 + 1e-9
    assert stats["efc_per_year"] > 0 and 0 < stats["self_sufficiency"] < 1
    scalar = fieldcheck.calibrate(soc, "lfp_250ah", 4.0, years=1.0)
    got = 100 * life_at(blast_life(soc, 900.0, 20.0, 1.0, "lfp_250ah", scalar), 1.0)["fade"]
    assert got == pytest.approx(4.0, abs=0.05)
