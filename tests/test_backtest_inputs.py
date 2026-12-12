import numpy as np
import pandas as pd
import pytest

from rcebattery.data import hold_steps, map_profiles, pv_from_weather
from rcebattery.evaluate import pme2_subsidy, steady_state
from rcebattery.tariffs import ImportTariff, NetBillingRules, marginal_deposit_value, settle


def test_map_profiles_keeps_weekday_and_local_clock_across_dst():
    # source: one week in January 2010 (GMT+1), value = weekday * 100 + hour, per 15 minutes
    src_idx = pd.date_range("2010-01-04", periods=7 * 96, freq="15min", tz="Etc/GMT-1")  # Monday 4 January
    local = src_idx.tz_convert("Europe/Berlin")
    src = pd.DataFrame({"h01": local.weekday * 100 + local.hour}, index=src_idx, dtype=float)
    tgt = pd.date_range("2026-03-28", "2026-03-30 23:45", freq="15min", tz="Europe/Warsaw")  # spring change on 29th
    out = map_profiles(src, tgt)
    tl = tgt.tz_convert("Europe/Warsaw")
    assert np.array_equal(out["h01"].to_numpy(), (tl.weekday * 100 + tl.hour).to_numpy(float))
    assert len(out.loc["2026-03-29"]) == 92  # the target day keeps its 23 hours


def test_hold_steps_spreads_hourly_means_and_pv_model_behaves():
    hours = pd.date_range("2026-06-01 10:00", periods=2, freq="h", tz="UTC")
    kw = pd.Series([2.0, 4.0], index=hours)
    steps = pd.date_range("2026-06-01 12:00", periods=8, freq="15min", tz="Europe/Warsaw")  # = 10:00 UTC
    e = hold_steps(kw, steps)
    assert e.iloc[:4].tolist() == [0.5] * 4 and e.iloc[4:].tolist() == [1.0] * 4
    w = pd.DataFrame({"poa_w_m2": [0.0, 1000.0, 1000.0], "t_air_c": [10.0, 0.0, 30.0]})
    p = pv_from_weather(w, losses=0.0)
    assert p.iloc[0] == 0.0 and p.iloc[1] > p.iloc[2]  # cold modules give more
    assert p.iloc[1] == pytest.approx(1.0 * (1 - 0.0035 * (0.0 + 31.25 - 25.0)))


def test_pme2_subsidy_rules():
    assert pme2_subsidy(20_000, 10, 4.5) == pytest.approx(6_000)  # 30 %
    assert pme2_subsidy(30_000, 10, 5.0) == pytest.approx(8_000)  # 800 PLN/kWh; 10 kWh = 2 x 5 kWp still qualifies
    assert pme2_subsidy(80_000, 25, 6.0) == pytest.approx(16_000)  # cap
    assert pme2_subsidy(20_000, 8, 3.0) == 0.0  # below the 10 kWh floor
    assert pme2_subsidy(30_000, 10, 6.8) == 0.0  # below 2 kWh per kWp (review of 2026-12-11, Q27)


def _daily(start, days, imp, exp):
    idx = pd.date_range(start, periods=days, freq="D", tz="Europe/Warsaw")
    return pd.DataFrame({"import_kwh": imp, "export_kwh": exp}, index=idx)


def test_marginal_deposit_value_is_one_when_used_and_capped_share_when_forfeited():
    tariff, rules = ImportTariff(energy_price=0.62, distribution_variable=0.40), NetBillingRules()
    g = _daily("2025-01-01", 800, 5.0, 0.0)
    summer = (g.index.month >= 5) & (g.index.month <= 8) & (g.index.year == 2025)
    g.loc[summer, "export_kwh"] = 60.0  # far more credit than five kWh a day of energy can use in 12 months
    bill = settle(g, pd.Series(0.5, index=g.index), tariff, rules)
    lam = marginal_deposit_value(bill, rules)
    assert lam.loc[pd.Period("2025-06")] == pytest.approx(0.30 / 1.23)
    assert lam.loc[pd.Period("2025-02")] == pytest.approx(1.0)
    assert np.isnan(lam.loc[pd.Period("2027-02")])  # still open at the end


def test_steady_state_without_exports_is_the_plain_yearly_bill():
    tariff, rules = ImportTariff(energy_price=0.62, distribution_variable=0.40), NetBillingRules()
    g = _daily("2025-12-01", 365, 10.0, 0.0)
    ss = steady_state(g, pd.Series(0.5, index=g.index), tariff, rules)
    assert ss["cost_pln"] == pytest.approx(365 * 10.0 * 1.02 + ss["capacity_fee_pln"])  # fee: tier of 3,650 kWh
    assert ss["capacity_fee_pln"] == pytest.approx(12 * 24.05 * 1.23)
    assert ss["refund_pln"] == 0.0 and ss["lambda"] == 1.0
    g.loc[g.index.month.isin([6, 7]), "export_kwh"] = 200.0  # summer surplus beyond any use
    ss = steady_state(g, pd.Series(0.5, index=g.index), tariff, rules)
    assert ss["forfeited_pln"] > 0 and ss["refund_pln"] > 0
    assert ss["lambda_by_month"].loc[6] == pytest.approx(0.30 / 1.23)


def test_weekly_block_bootstrap_recentres_on_the_exact_difference():
    from rcebattery.evaluate import weekly_block_bootstrap

    rng = np.random.default_rng(0)
    rows, net = [], {}
    for i in range(9):
        h = f"h{i}"
        base = rng.normal(0, 5, 53)
        rows += [{"household": h, "pv_sizing": 1.0, "controller": "A", "weeks": list(base + 2.0)},
                 {"household": h, "pv_sizing": 1.0, "controller": "B", "weeks": list(base)}]
        net[h] = {"A": 100.0 + i, "B": 0.0}
    weekly = pd.DataFrame(rows)
    med, lo, hi = weekly_block_bootstrap(weekly, pd.DataFrame(net).T, "A", "B", 1.0)
    assert med == pytest.approx(104.0)
    assert lo == pytest.approx(hi, abs=1e-9) and lo == pytest.approx(104.0)  # constant weekly gap: no spread
    rows[0]["weeks"] = list(np.asarray(rows[0]["weeks"]) + rng.normal(0, 50, 53))
    med, lo, hi = weekly_block_bootstrap(pd.DataFrame(rows), pd.DataFrame(net).T, "A", "B", 1.0)
    assert lo <= med <= hi
