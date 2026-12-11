import numpy as np
import pandas as pd
import pytest

from rcebattery.evaluate import H3_PATH_T, Config, NpvTable, npv_terms, pme2_subsidy

CFG = Config()
SAVING = {0.0: 0.0, 2.5: 200.0, 5.0: 350.0, 10.0: 450.0, 20.0: 480.0}  # concave, as households' sweeps are


def disc(years):
    return (1.0 / (1.0 + CFG.discount_rate) ** np.arange(1, years + 1)).sum()


def test_without_fade_every_valuation_is_the_plain_annuity():
    flat = np.zeros_like(H3_PATH_T)
    for val in ("none", "valued", "proportional", "cost"):
        a, b = npv_terms(SAVING, flat, 10.0, val, 10, CFG)
        assert a == pytest.approx(450.0 * disc(10))
        assert b == pytest.approx(10.0)


def test_valued_fade_costs_little_on_a_flat_saving_curve_and_more_on_a_steep_one():
    path = 0.015 * H3_PATH_T  # 1.5 points a year, never below 80 % within 10 years
    none_big = npv_terms(SAVING, path, 20.0, "none", 10, CFG)[0]
    val_big, b_big = npv_terms(SAVING, path, 20.0, "valued", 10, CFG)
    prop_big = npv_terms(SAVING, path, 20.0, "proportional", 10, CFG)[0]
    none_small = npv_terms(SAVING, path, 2.5, "none", 10, CFG)[0]
    val_small = npv_terms(SAVING, path, 2.5, "valued", 10, CFG)[0]
    assert b_big == pytest.approx(20.0)  # no replacement
    assert prop_big < val_big < none_big  # a faded 20 kWh battery still covers most of the saving
    assert (none_small - val_small) / none_small > (none_big - val_big) / none_big


def test_replacement_when_state_of_health_falls_below_80_percent():
    path = 0.03 * H3_PATH_T  # 3 points a year: below 80 % after year 7
    a, b = npv_terms(SAVING, path, 10.0, "proportional", 10, CFG)
    d = 1.0 / (1.0 + CFG.discount_rate) ** 7
    assert b == pytest.approx(10.0 + CFG.replacement_share * 10.0 * d)
    # years 1-7 at SoH 1 - 0.03 (y - 0.5), years 8-10 restart from a new battery
    soh = [1 - 0.03 * (y - 0.5) for y in range(1, 8)] + [1 - 0.03 * (y - 0.5) for y in range(1, 4)]
    assert a == pytest.approx(sum(450.0 * s / (1 + CFG.discount_rate) ** y for y, s in enumerate(soh, 1)))


def test_cost_of_capacity_charges_replacement_cost_times_fade():
    path = 0.02 * H3_PATH_T
    a, b = npv_terms(SAVING, path, 10.0, "cost", 10, CFG)
    assert a == pytest.approx(450.0 * disc(10))
    assert b == pytest.approx(10.0 * (1 + CFG.replacement_share * 0.02 / CFG.end_of_life_fade * disc(10)))


def test_optimum_ties_to_the_smaller_capacity_and_pme2_steps_at_10_kwh():
    caps = [2.5, 10.0]
    rows = []
    for hh, a in (("pays", (1000.0, 3000.0)), ("never", (10.0, 20.0)), ("tie", (500.0, 1250.0)),
                  ("subsidy", (10.0, 2200.0))):
        for k, ak in zip(caps, a):
            rows.append({"household": hh, "pv_sizing": 1.0, "controller": "C1", "model": "m", "scenario": "s",
                         "valuation": "none", "years": 10, "capacity_kwh": k, "a": ak, "b": k, "pv_kwp": 4.0})
    tab = NpvTable(pd.DataFrame(rows))
    o = tab.optimum(100.0).set_index("household")
    assert o.loc["pays", "k_opt"] == 10.0 and o.loc["pays", "npv_opt"] == pytest.approx(2000.0)
    assert o.loc["never", "k_opt"] == 0.0 and o.loc["never", "npv_opt"] == 0.0
    assert o.loc["tie", "k_opt"] == 2.5  # 500 - 250 = 1250 - 1000
    plain, sub = tab.optimum(300.0).set_index("household"), tab.optimum(300.0, pme2=True).set_index("household")
    assert plain.loc["subsidy", "k_opt"] == 0.0  # 2200 - 3000 < 0
    assert sub.loc["subsidy", "k_opt"] == 10.0  # + 30 % of 3000
    assert sub.loc["subsidy", "npv_opt"] == pytest.approx(2200.0 - 3000.0 + pme2_subsidy(3000.0, 10.0, 4.0))
    be = tab.break_even().set_index("household")["break_even"]
    assert be["pays"] == 390.0 and be["never"] == 0.0  # 1000 / 2.5 = 400 only breaks even, so 390 is the last


def test_compress_spread_keeps_the_daily_mean_and_scales_every_difference():
    from rcebattery.evaluate import compress_spread

    idx = pd.date_range("2026-06-01", periods=3 * 96, freq="15min", tz="Europe/Warsaw")
    rng = np.random.default_rng(3)
    rce = pd.Series(rng.normal(0.4, 0.3, idx.size), index=idx)
    c = compress_spread(rce, 0.5)
    day = idx.normalize()
    assert np.allclose(c.groupby(day).mean(), rce.groupby(day).mean())
    for d in day.unique():
        a, b = rce[day == d], c[day == d]
        assert np.allclose(b - b.mean(), 0.5 * (a - a.mean()))
    assert np.allclose(compress_spread(rce, 1.0), rce)


def test_cost_model_fixed_part_replacement_decline_and_break_even():
    from rcebattery.evaluate import Finance, break_even_per_kwh, cost_terms, fade_schedule, npv_cost

    flat = np.zeros_like(H3_PATH_T)
    t = cost_terms(SAVING, flat, 10.0, "valued", Finance())
    assert t["b"] == 0.0 and t["a"] == pytest.approx(450.0 * disc(10))
    assert npv_cost(t["a"], t["b"], 10.0, 2000.0, 300.0, False, 4.0) == pytest.approx(t["a"] - 5000.0)
    v = break_even_per_kwh(t["a"], t["b"], 10.0, 2000.0, False, 4.0)
    assert v == pytest.approx((t["a"] - 2000.0) / 10.0, rel=1e-6)
    steep = 0.03 * H3_PATH_T  # below 80 % after year 7
    mid, repl, end = fade_schedule(steep, Finance())
    assert repl == [7] and mid[7] == pytest.approx(1 - 0.015) and end == pytest.approx(1 - 0.09)
    b0, b3 = (cost_terms(SAVING, steep, 10.0, "proportional", Finance(decline=g))["b"] for g in (0.0, 0.03))
    d7 = 1.0 / 1.05 ** 7
    assert b0 == pytest.approx(10 * d7) and b3 == pytest.approx(10 * 0.97 ** 7 * d7)
    res = cost_terms(SAVING, steep, 10.0, "proportional", Finance(residual=True, decline=0.0))["b"]
    assert res == pytest.approx(10 * d7 - 10 * (0.91 - 0.8) / 0.2 / 1.05 ** 10)


def test_residual_value_credits_the_life_left_above_the_threshold():
    disc10 = 1.05 ** -10
    slow = 0.01 * H3_PATH_T  # 90 % after 10 years: half the life above 80 % is left
    a0, b0 = npv_terms(SAVING, slow, 10.0, "proportional", 10, CFG)
    a1, b1 = npv_terms(SAVING, slow, 10.0, "proportional", 10, CFG, residual=True)
    assert a1 == a0
    assert b0 - b1 == pytest.approx(CFG.replacement_share * 10.0 * 0.5 * disc10)
    fast = 0.03 * H3_PATH_T  # replaced after year 7; three years on the new battery leave 91 %
    b_fast = npv_terms(SAVING, fast, 10.0, "proportional", 10, CFG)[1]
    b_fast_r = npv_terms(SAVING, fast, 10.0, "proportional", 10, CFG, residual=True)[1]
    assert b_fast - b_fast_r == pytest.approx(CFG.replacement_share * 10.0 * (0.11 / 0.2) * disc10)
