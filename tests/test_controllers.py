import numpy as np
import pandas as pd
import pytest

from rcebattery import STEP_HOURS
from rcebattery.cli import synthetic
from rcebattery.controllers import Battery, Site, greedy, linear_cost, no_battery, perfect_foresight

SITE = Site(export_cap_kw=4.0)
BAT = Battery(capacity_kwh=10.0, power_kw=5.0)


@pytest.fixture(scope="module")
def inputs():
    return synthetic(days=3, pv_kwp=8.0)


def prices(df):
    imp = pd.Series(1.07, index=df.index)
    exp = np.maximum(df["rce"], 0.0) * 1.23
    return imp, exp


def check_balances(df, flows, battery, site):
    pv_side = flows[["pv_load", "pv_ch", "pv_exp", "curt"]].sum(axis=1)
    house = flows[["pv_load", "dis_load", "imp"]].sum(axis=1)
    assert np.allclose(pv_side, df["pv_kwh"], atol=1e-6)
    assert np.allclose(house, df["load_kwh"], atol=1e-6)
    exported = flows["pv_exp"] + flows["dis_exp"]
    assert (exported <= site.export_cap_kw * STEP_HOURS + 1e-6).all()
    assert (flows["soc"] >= battery.e_min - 1e-6).all() and (flows["soc"] <= battery.e_max + 1e-6).all()
    e_prev = np.r_[battery.soc_initial * battery.capacity_kwh, flows["soc"].to_numpy()[:-1]]
    delta = (flows["pv_ch"] + flows["grid_ch"]) * battery.eta_charge - (flows["dis_load"] + flows["dis_exp"]) / battery.eta_discharge
    assert np.allclose(flows["soc"].to_numpy() - e_prev, delta.to_numpy(), atol=1e-6)


def test_greedy_balances_and_export_cap(inputs):
    flows = greedy(inputs, BAT, SITE)
    check_balances(inputs, flows, BAT, SITE)
    assert flows["grid_ch"].sum() == 0 and flows["dis_exp"].sum() == 0


def test_lp_balances_and_export_cap(inputs):
    imp, exp = prices(inputs)
    flows = perfect_foresight(inputs, BAT, SITE, imp, exp)
    check_balances(inputs, flows, BAT, SITE)
    assert flows["grid_ch"].sum() == pytest.approx(0.0, abs=1e-9)  # off in the main run


def test_zero_capacity_equals_no_battery(inputs):
    empty = Battery(capacity_kwh=0.0, power_kw=0.0, soc_initial=0.0, soc_min=0.0)
    a = greedy(inputs, empty, SITE)
    b = no_battery(inputs, SITE)
    pd.testing.assert_frame_equal(a, b)


def test_perfect_foresight_not_worse_than_greedy(inputs):
    imp, exp = prices(inputs)
    single_window = perfect_foresight(inputs, BAT, SITE, imp, exp, lookahead_days=10)
    g = greedy(inputs, BAT, SITE)
    # same objective, C1 is feasible for the LP; the LP may end with less energy stored, so compare at equal end SoC
    # by valuing leftover energy at zero for both: LP cost must not exceed greedy cost.
    assert linear_cost(single_window, imp, exp) <= linear_cost(g, imp, exp) + 1e-6


def test_no_arbitrage_when_buying_and_selling_prices_are_equal_and_storage_is_lossless():
    idx = pd.date_range("2026-06-01", periods=96, freq="15min", tz="Europe/Warsaw")
    df = pd.DataFrame({"pv_kwh": 0.0, "load_kwh": 0.25}, index=idx)
    lossless = Battery(capacity_kwh=10.0, power_kw=5.0, eta_charge=1.0, eta_discharge=1.0, soc_initial=0.05)
    price = pd.Series(1.0, index=idx)
    site = Site(export_cap_kw=4.0, allow_grid_charging=True)
    flows = perfect_foresight(df, lossless, site, price, price, lookahead_days=0)
    assert linear_cost(flows, price, price) == pytest.approx(linear_cost(no_battery(df, site), price, price))


def test_highspy_and_linprog_paths_agree():
    import rcebattery.controllers as ctl

    if ctl._highspy is None:
        pytest.skip("highspy not installed")
    df = synthetic(days=2)
    args = (df["pv_kwh"].to_numpy(), df["load_kwh"].to_numpy(), np.full(len(df), 1.02),
            df["rce"].clip(lower=0).to_numpy() * 1.23, Battery(10, 5), Site(export_cap_kw=7), 2.0, 0.19)
    fast = ctl._lp_window(*args)
    saved, ctl._highspy = ctl._highspy, None
    try:
        slow = ctl._lp_window(*args)
    finally:
        ctl._highspy = saved

    def cost(x):
        return float((x[:, 6] * 1.02).sum() - (x[:, 2] * args[3]).sum() - (x[:, 5] * (args[3] - 0.19)).sum()
                     + 0.19 * x[:, 4].sum())

    assert cost(fast) == pytest.approx(cost(slow), abs=1e-6)
