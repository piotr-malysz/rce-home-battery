import pandas as pd
import pytest

from rcebattery.ageing import CycleLife, counted_cycles, cycle_damage, equivalent_full_cycles
from rcebattery.data import parse_rce
from rcebattery.economics import Investment, npv


def test_one_full_cycle():
    soc = pd.Series([0.0, 0.5, 1.0, 0.5, 0.0])
    assert equivalent_full_cycles(soc) == pytest.approx(1.0)
    cyc = counted_cycles(soc)
    assert cyc["depth"].max() == pytest.approx(1.0)
    life = CycleLife(n_ref=1000, d_ref=1.0, k=1.0)
    assert cycle_damage(cyc, life) == pytest.approx(cyc["count"].sum() / 1000)


def test_shallow_cycles_cost_less_per_kwh_when_k_above_one():
    deep = counted_cycles(pd.Series([0.0, 1.0, 0.0]))
    shallow = counted_cycles(pd.Series([0.0, 0.5, 0.0, 0.5, 0.0]))
    life = CycleLife(n_ref=1000, d_ref=1.0, k=1.5)
    # same SoC travel, deeper cycle does more damage
    assert cycle_damage(deep, life) > cycle_damage(shallow, life)


def test_parse_rce_moves_end_stamp_to_start_and_converts_units():
    raw = pd.DataFrame({"dtime": ["2025-10-01 00:15", "2025-10-01 00:30"], "period": ["00:00 - 00:15", "00:15 - 00:30"],
                        "rce_pln": [400.0, -20.0], "business_date": ["2025-10-01", "2025-10-01"]})
    s = parse_rce(raw)
    assert str(s.index[0].tz) == "Europe/Warsaw"
    assert s.index[0].strftime("%H:%M") == "00:00"
    assert list(s) == pytest.approx([0.40, -0.02])


def test_npv_replaces_battery_below_threshold():
    inv = Investment(capex_pln=30000, years=10, discount_rate=0.0, replacement_soh=0.8, replacement_cost_share=0.5)
    out = npv(yearly_saving_pln=2000, yearly_fade=0.06, inv=inv)
    assert out["replacements"] == 2
    assert out["npv_pln"] < 0


def test_parse_rce_places_the_repeated_autumn_hour_by_order():
    ends = pd.date_range("2025-10-26 00:15", periods=12, freq="15min").strftime("%Y-%m-%d %H:%M:%S")
    labels = (list(ends)  # period ends, local clock, as PSE labels them
              + ["2025-10-26 02a:15:00", "2025-10-26 02a:30:00", "2025-10-26 02a:45:00", "2025-10-26 03a:00:00"])
    raw = pd.DataFrame({"dtime": labels, "rce_pln": range(16), "business_date": "2025-10-26"})
    s = parse_rce(raw)
    assert s.index.is_unique and len(s) == 16
    assert (s.index[12] - s.index[11]) == pd.Timedelta(minutes=15)  # no jump back at the repeated hour
    assert s.index[8].utcoffset() == pd.Timedelta(hours=2) and s.index[12].utcoffset() == pd.Timedelta(hours=1)
    with pytest.raises(ValueError):
        parse_rce(pd.DataFrame({"rce_pln": range(97), "business_date": "2026-03-29"}))  # a 23-hour day
    with pytest.raises(ValueError, match="labelled"):  # rows out of order (review of 2026-12-11, Q12)
        parse_rce(raw.iloc[[1, 0, *range(2, 16)]])
