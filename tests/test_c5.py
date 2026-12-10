"""C5: calendar ageing cost in the LP, the MPC options and the delayed-charging rule C1d (PLAN.md, "C5")."""

import numpy as np
import pandas as pd
import pytest
from test_mpc import _perfect_pv, _setup

from rcebattery.ageing import calendar_cost_lines, naumann_life, naumann_soc_stress
from rcebattery.controllers import FLOW_COLUMNS, Battery, Site, _lp_window, greedy
from rcebattery.mpc import c1_delayed, c3_mpc
from rcebattery.plant import DEVICES

SOC = FLOW_COLUMNS.index("soc")


def test_calendar_lines_are_a_convex_envelope_with_the_registered_level():
    lines = calendar_cost_lines(10.0, 1400.0)
    slopes = [b for _, b in lines]
    assert all(b2 > b1 for b1, b2 in zip(slopes, slopes[1:]))  # convex
    soc = np.linspace(0.05, 1.0, 96)
    env = np.max([a + b * 10.0 * soc for a, b in lines], axis=0)
    true = naumann_soc_stress(soc)
    # level: the envelope touches g at 0.05 and 1.0, so env / g there is the constant A of PLAN.md (0.0334 PLN/step)
    assert env[0] / true[0] == pytest.approx(0.0334, abs=2e-4)
    assert env[-1] / true[-1] == pytest.approx(env[0] / true[0], rel=1e-9)
    grid = np.round(np.arange(0.05, 1.0001, 0.05), 2)
    env_grid = np.max([a + b * 10.0 * grid for a, b in lines], axis=0)
    assert (env_grid <= naumann_soc_stress(grid) * env[0] / true[0] + 1e-12).all()  # the lower envelope of g
    half = calendar_cost_lines(10.0, 1400.0, scale=0.5)
    assert np.allclose(np.array(half), 0.5 * np.array(lines))


def test_calendar_cost_matches_the_marginal_change_in_scored_ageing():
    """At a constant SoC of 0.35 (the reference), raising one day a year to 0.45 changes the annual calendar cost
    (as scored: K c_repl / 0.2 x loss after 10 years / 10) by A x (g(0.45) - g(0.35)) x 96, to first order."""
    steps = 365 * 96
    base = np.full(steps + 1, 0.35)
    bumped = base.copy()
    bumped[1:97] = 0.45
    cost = []
    for soc in (base, bumped):
        life = naumann_life(soc, 900.0, 20.0, 10.0)
        cost.append(10.0 * 1400.0 / 0.2 * float(life["calendar_loss"].iloc[-1]) / 10.0)
    a_coef = 10.0 * 1400.0 / 0.2 * 1.1173663e-5 * 900.0 / (2 * np.sqrt(10 * 365 * 86400.0 * naumann_soc_stress(0.35)))
    predicted = a_coef * (naumann_soc_stress(0.45) - naumann_soc_stress(0.35)) * 96
    assert cost[1] - cost[0] == pytest.approx(predicted, rel=0.01)


def _day(n=96):
    t = np.arange(n)
    pv = np.where((t >= 36) & (t < 64), 1.0, 0.0)  # 09:00-16:00, 4 kW
    load = np.where(t >= 72, 0.5, 0.05)  # evening 2 kW
    return pv, load


def test_lp_with_calendar_cost_charges_later_and_still_serves_the_evening():
    pv, load = _day()
    battery = Battery(capacity_kwh=10.0, power_kw=5.0, soc_initial=0.05)
    site = Site(export_cap_kw=10.0)
    imp, exp = np.full(96, 1.02), np.full(96, 0.30)
    lines = calendar_cost_lines(10.0, 1400.0)
    plain = _lp_window(pv, load, imp, exp, battery, site, 0.5, 0.188)
    cal = _lp_window(pv, load, imp, exp, battery, site, 0.5, 0.188, calendar_lines=lines)
    assert cal[:, SOC].mean() < plain[:, SOC].mean() - 0.1
    dis = FLOW_COLUMNS.index("dis_load")
    assert cal[:, dis].sum() == pytest.approx(plain[:, dis].sum(), rel=1e-6)  # the same evening coverage


def test_c3_options_and_c1d_keep_balances():
    df, battery, site = _setup(days=10)
    dev = DEVICES["median"]
    imp = np.full(len(df), 1.02)
    lines = calendar_cost_lines(battery.capacity_kwh, 1400.0)
    for opts in ({"calendar_lines": lines}, {"calendar_lines": lines, "charge_free": False}):
        f = c3_mpc(df, battery, site, dev, imp, pd.Series(1.0, index=range(1, 13)), 0.188, _perfect_pv(df, 1.0), 1.0,
                   export_floor="import", **opts)
        assert np.allclose(f["pv_load"] + f["pv_ch"] + f["pv_exp"] + f["curt"], df["pv_kwh"])
        assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])
        assert f["soc"].min() >= battery.e_min - 1e-9 and f["soc"].max() <= battery.e_max + 1e-9
    d = c1_delayed(df, battery, site, dev, _perfect_pv(df, 1.0), 1.0)
    g = greedy(df, battery, site, dev)
    assert np.allclose(d["pv_load"] + d["pv_ch"] + d["pv_exp"] + d["curt"], df["pv_kwh"])
    assert np.allclose(d["pv_load"] + d["dis_load"] + d["imp"], df["load_kwh"])
    assert d["dis_exp"].sum() == 0.0 and d["soc"].mean() < g["soc"].mean()


def test_c1d_without_forecast_surplus_is_c1():
    df, battery, site = _setup(days=5)
    fc = _perfect_pv(df, 1.0)
    fc.raw[:] = 0.0
    dev = DEVICES["median"]
    pd.testing.assert_frame_equal(c1_delayed(df, battery, site, dev, fc, 1.0)[greedy(df, battery, site, dev).columns],
                                  greedy(df, battery, site, dev), atol=1e-9)
