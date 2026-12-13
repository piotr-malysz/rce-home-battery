"""Code review of 2026-12-13: the cache fingerprint covers the vendored ageing models and the LP solvers; the switches
that reproduce earlier results are arguments, not module globals; the correction factor comes from the rules."""

import inspect

import numpy as np
import pandas as pd
import pytest

from rcebattery import controllers, mpc
from rcebattery import evaluate as ev
from rcebattery.cli import synthetic
from rcebattery.controllers import Battery, Site, _lp_window, grid_flows, perfect_foresight
from rcebattery.plant import DEVICES
from rcebattery.tariffs import ImportTariff, NetBillingRules, capacity_fee_yearly


def _perfect_pv(df: pd.DataFrame) -> mpc.PvForecaster:
    """A forecaster that knows the PV of 1 kWp exactly (as in test_mpc)."""
    hour_start = df.index.tz_convert("UTC").floor("h")
    day, _, _ = mpc._local_days(df.index)
    return mpc.PvForecaster(index=df.index, raw=np.vstack([df["pv_kwh"].to_numpy()] * 3),
                            bias=np.ones((3, day.max() + 1)),
                            valid_end_h=(hour_start.as_unit("ns").asi8 // 3_600_000_000_000 + 1).astype(float), day=day)


def test_no_module_switches_left():
    for module, name in ((controllers, "CAP_DEFICIT_IN_HULL"), (controllers, "NET_PER_STEP"),
                         (mpc, "RESERVE_UNTIL_CHARGE"), (mpc, "HOURLY_EXPORT_PRICE"), (ev, "CAPACITY_FEE_TIERS")):
        assert not hasattr(module, name), f"{module.__name__}.{name}"
    for func in (_lp_window, perfect_foresight, mpc.c3_mpc, ev.cstar_plan):
        assert inspect.signature(func).parameters["cap_deficit"].default is True
    assert inspect.signature(grid_flows).parameters["net"].default is True


def test_fingerprint_covers_subpackages(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "sub").mkdir(parents=True)
    (pkg / "a.py").write_text("x = 1\n")
    (pkg / "sub" / "b.py").write_text("y = 1\n")
    before = ev.code_fingerprint(pkg)
    assert ev.code_fingerprint(pkg) == before
    (pkg / "sub" / "b.py").write_text("y = 2\n")
    assert ev.code_fingerprint(pkg) != before


def test_fingerprint_covers_the_solver_versions(monkeypatch):
    import importlib.metadata

    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.0")
    old = ev.code_fingerprint()
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "2.0")
    assert ev.code_fingerprint() != old


def test_capacity_fee_is_a_rule():
    idx = pd.date_range("2025-12-01", "2026-11-30 23:45", freq="15min", tz="Europe/Warsaw")
    g = pd.DataFrame({"import_kwh": 0.05, "export_kwh": 0.0}, index=idx)  # 1,752 kWh a year
    args = (g, pd.Series(0.4, index=idx), ImportTariff(0.6, 0.4))
    with_fee = ev.steady_state(*args, NetBillingRules())
    without = ev.steady_state(*args, NetBillingRules(capacity_fee=False))
    assert without["capacity_fee_pln"] == 0.0
    assert with_fee["cost_pln"] - without["cost_pln"] == pytest.approx(capacity_fee_yearly(1752.0))


def test_cap_deficit_false_keeps_the_old_hull():
    """A house deficit above the battery's power: the old hull stops all discharge, the fixed one serves the house."""
    n = 8
    battery, site = Battery(capacity_kwh=10.0, power_kw=5.0), Site(export_cap_kw=5.0)
    args = (np.zeros(n), np.full(n, 2.0), np.full(n, 1.0), np.full(n, 0.1), battery, site, 5.0, 0.0)
    old = _lp_window(*args, cap_deficit=False)
    fixed = _lp_window(*args)
    dis_load = controllers.FLOW_COLUMNS.index("dis_load")
    assert old[:, dis_load].sum() == pytest.approx(0.0, abs=1e-9)
    assert fixed[:, dis_load].sum() > 1.0


@pytest.mark.parametrize("opts", [{"reserve_until_charge": False}, {"hourly_export": False}, {"cap_deficit": False}])
def test_c3_round1_switches_are_arguments(opts):
    df = synthetic(days=4)
    battery, site = Battery(capacity_kwh=8.0, power_kw=4.0, soc_initial=0.05), Site(export_cap_kw=8.0)
    f = mpc.c3_mpc(df, battery, site, DEVICES["median"], np.full(len(df), 1.02), pd.Series(1.0, index=range(1, 13)),
                   0.0, _perfect_pv(df), 1.0, export_floor="import", **opts)
    assert np.allclose(f["pv_load"] + f["pv_ch"] + f["pv_exp"] + f["curt"], df["pv_kwh"])
    assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])


def test_weekly_value_takes_the_factor_from_the_rules():
    idx = pd.date_range("2026-06-01", periods=7 * 96, freq="15min", tz="Europe/Warsaw")
    d = pd.DataFrame({"rce": 0.4}, index=idx)
    flows = pd.DataFrame({"imp": 0.0, "grid_ch": 0.0, "pv_exp": 0.1, "dis_exp": 0.0}, index=idx)
    lam, imp, win = pd.Series(1.0, index=range(1, 13)), np.zeros(len(idx)), np.ones(len(idx), dtype=bool)
    full = ev._weekly_value(d, flows, lam, imp, win, NetBillingRules())
    plain = ev._weekly_value(d, flows, lam, imp, win, NetBillingRules(correction_factor=1.0))
    assert full[0] == pytest.approx(7 * 96 * 0.1 * 0.4 * 1.23)
    assert full[0] / plain[0] == pytest.approx(1.23)
