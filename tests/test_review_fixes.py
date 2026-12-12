"""Fixes from the review of 2026-12-11 (results/review/answers.md)."""

import numpy as np
import pandas as pd
import pytest

from rcebattery import STEP_HOURS
from rcebattery import evaluate as ev
from rcebattery.controllers import FLOW_COLUMNS, Battery, Site, _lp_window, grid_flows
from rcebattery.mpc import DynamicImport
from rcebattery.tariffs import ImportTariff, NetBillingRules

DIS_LOAD = FLOW_COLUMNS.index("dis_load")


def test_battery_serves_a_house_whose_deficit_exceeds_its_power():
    """Q1: one step, house needs 3 kWh, the battery can give 1.25 kWh; it must give them."""
    bat = Battery(capacity_kwh=10.0, power_kw=5.0, soc_min=0.05, soc_initial=0.9)
    x = _lp_window(np.zeros(1), np.array([3.0]), np.array([1.0]), np.array([0.1]), bat, Site(export_cap_kw=5.0),
                   9.0, 0.1)
    assert x[0, DIS_LOAD] == pytest.approx(5.0 * STEP_HOURS)


def test_meter_nets_import_and_export_within_a_step():
    """Q10-11: standby drawn while PV exports is netted."""
    idx = pd.date_range("2026-06-01 12:00", periods=2, freq="15min", tz="Europe/Warsaw")
    flows = pd.DataFrame(0.0, index=idx, columns=[*FLOW_COLUMNS, "standby"])
    flows["pv_exp"] = [1.0, 0.0]
    flows["standby"] = [0.01, 0.01]
    net, gross = grid_flows(flows), grid_flows(flows, net=False)
    assert net["import_kwh"].tolist() == pytest.approx([0.0, 0.01])
    assert net["export_kwh"].tolist() == pytest.approx([0.99, 0.0])
    assert gross["import_kwh"].sum() == pytest.approx(0.02)


def test_dynamic_tariff_plans_on_the_hourly_mean():
    """Q26: four quarter-hours of one hour get the same import price, the mean of their prices."""
    dyn = DynamicImport(np.zeros(8), adder=0.0, vat=1.0, hour=np.repeat([0, 1], 4))
    p = dyn(np.array([0.1, 0.2, 0.3, 0.4, 1.0, 1.0, 1.0, 1.0]), np.arange(8))
    assert p[:4] == pytest.approx([0.25] * 4) and p[4:] == pytest.approx([1.0] * 4)
    assert dyn(np.array([0.3, 0.4]), np.array([2, 3])) == pytest.approx([0.35, 0.35])  # within the window only


def test_marginal_wear_is_the_average_times_the_elasticity():
    cfg = ev.Config()
    assert cfg.wear_cost(ev.HEADLINE) == pytest.approx(0.51 * cfg.wear_cost_average(ev.HEADLINE))
    assert cfg.wear_cost(ev.HIGH) == pytest.approx(ev.HIGH_MARGINAL_SHARE * cfg.wear_cost_average(ev.HIGH))


def test_battery_power_stays_within_2_2_times_pv():
    cfg = ev.Config()
    assert ev.make_battery(20.0, 10.0, 4.0, cfg).power_kw == pytest.approx(8.8)
    assert ev.make_battery(10.0, 5.0, 4.5, cfg).power_kw == pytest.approx(5.0)


def test_steady_state_repeats_by_calendar_year():
    """Q32: the third year starts on 1 December again, also across 29 February 2028."""
    idx = pd.date_range("2025-12-01", "2026-12-01", freq="15min", tz="Europe/Warsaw", inclusive="left")
    moved = ev._add_years(idx, 2)
    assert moved[0] == pd.Timestamp("2027-12-01", tz="Europe/Warsaw")
    noon = moved[idx == pd.Timestamp("2026-03-01 12:00", tz="Europe/Warsaw")][0]
    assert noon == pd.Timestamp("2028-03-01 12:00", tz="Europe/Warsaw")  # 730 days would give 29 February
    g = pd.DataFrame({"import_kwh": 0.1, "export_kwh": 0.0}, index=idx)
    out = ev.steady_state(g, pd.Series(0.3, index=idx), ImportTariff(energy_price=0.6, distribution_variable=0.4),
                          NetBillingRules())
    assert out["cost_pln"] - out["capacity_fee_pln"] == pytest.approx(0.1 * len(idx))


def test_seasons_of_weekly_blocks():
    s = ev.week_seasons(53)
    assert s[0] == 0 and s[13] == 1 and s[26] == 2 and s[40] == 3 and set(s) == {0, 1, 2, 3}


def test_fifteen_year_horizon_credits_the_life_left():
    """Q21: a battery replaced in year 7 is credited at year 15 for the life its successor has left."""
    t = ev.H3_PATH_T
    fast = 0.03 * t
    saving = {0.0: 0.0, 10.0: 400.0}
    _, b_plain = ev.npv_terms(saving, fast, 10.0, "proportional", 15, ev.Config())
    _, b_res = ev.npv_terms(saving, fast, 10.0, "proportional", 15, ev.Config(), residual=True)
    assert b_res < b_plain
    fin = ev.FINANCE_VARIANTS["15 years"]
    assert fin.years == 15 and fin.residual


def test_cstar_keeps_the_cheapest_of_its_passes(monkeypatch):
    """Q8: when the deposit iteration cycles, the cheaper plan is kept, not the last one."""
    idx = pd.date_range("2025-12-01", periods=4, freq="15min", tz="Europe/Warsaw")
    d = pd.DataFrame({"pv_kwh": 0.0, "load_kwh": 0.0, "rce": 0.5}, index=idx)
    costs = iter([200.0, 260.0, 200.0, 260.0, 200.0])
    lams = iter([pd.Series(0.24, index=range(1, 13)), pd.Series(1.0, index=range(1, 13))] * 3)
    plans = iter(range(10))
    monkeypatch.setattr(ev, "perfect_foresight", lambda *a, **k: next(plans))
    monkeypatch.setattr(ev, "execute", lambda *a, **k: pd.DataFrame({"soc": 0.5}, index=idx))
    monkeypatch.setattr(ev, "_score", lambda *a, **k: {"cost_pln": next(costs), "_lambda_by_month": next(lams)})
    monkeypatch.setattr(ev, "_ageing", lambda *a, **k: [{"fade_pp_per_year": 0.0}])
    bat = ev.Battery(capacity_kwh=10.0, power_kw=5.0)
    plan, lam = ev.cstar_plan(d, bat, None, None, pd.Series(1.0, index=range(1, 13)), None, NetBillingRules(), 0.1)
    assert plan == 0 and float(lam.iloc[0]) == 1.0


def test_cstar_chooses_by_bill_plus_ageing(monkeypatch):
    """Second review, point 6: a pass with a lower bill but more ageing loses to one with the lower total."""
    idx = pd.date_range("2025-12-01", periods=4, freq="15min", tz="Europe/Warsaw")
    d = pd.DataFrame({"pv_kwh": 0.0, "load_kwh": 0.0, "rce": 0.5}, index=idx)
    costs = iter([200.0, 210.0, 200.0, 210.0, 200.0])
    fades = iter([2.0, 1.0, 2.0, 1.0, 2.0])  # pp/yr: 10 kWh x replacement cost x 1 pp / 20 pp is far above 10 PLN
    lams = iter([pd.Series(0.24, index=range(1, 13)), pd.Series(1.0, index=range(1, 13))] * 3)
    plans = iter(range(10))
    monkeypatch.setattr(ev, "perfect_foresight", lambda *a, **k: next(plans))
    monkeypatch.setattr(ev, "execute", lambda *a, **k: pd.DataFrame({"soc": 0.5}, index=idx))
    monkeypatch.setattr(ev, "_score", lambda *a, **k: {"cost_pln": next(costs), "_lambda_by_month": next(lams)})
    monkeypatch.setattr(ev, "_ageing", lambda *a, **k: [{"fade_pp_per_year": next(fades)}])
    bat = ev.Battery(capacity_kwh=10.0, power_kw=5.0)
    plan, _ = ev.cstar_plan(d, bat, None, None, pd.Series(1.0, index=range(1, 13)), None, NetBillingRules(), 0.1)
    assert plan == 1
