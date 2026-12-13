"""Second corrections of 2026-12-12 (PLAN.md, "Second corrections, design"): settlement rules from the source search
and the second review's points."""

import numpy as np
import pandas as pd
import pytest

from rcebattery import data, mpc
from rcebattery import evaluate as ev
from rcebattery.tariffs import (
    ImportTariff,
    NetBillingRules,
    balance_hourly,
    hourly_export_price,
    marginal_deposit_value,
    settle,
)


def test_switches_are_on():
    """The corrections are the defaults (arguments since 2026-12-13, module switches before)."""
    import inspect

    params = inspect.signature(mpc.c3_mpc).parameters
    assert params["reserve_until_charge"].default is True and params["hourly_export"].default is True
    rules = NetBillingRules()
    assert rules.netting == "hour" and rules.deposit_next_month and not rules.refund_base_includes_factor
    assert rules.capacity_fee


def test_balance_hourly_splits_the_net_amount_over_the_hour():
    idx = pd.date_range("2026-03-29 01:00", periods=8, freq="15min", tz="Europe/Warsaw")  # across the spring change
    g = pd.DataFrame({"import_kwh": [0.4, 0, 0, 0, 0, 0.2, 0, 0], "export_kwh": [0, 1.2, 0, 0, 0, 0, 0, 0]}, index=idx)
    h = balance_hourly(g)
    assert h["export_kwh"].iloc[:4].tolist() == pytest.approx([0.2] * 4)
    assert h["import_kwh"].iloc[:4].sum() == 0.0
    assert h["import_kwh"].iloc[4:].tolist() == pytest.approx([0.05] * 4)
    assert (h["import_kwh"] - h["export_kwh"]).sum() == pytest.approx((g["import_kwh"] - g["export_kwh"]).sum())


def test_hourly_export_price_is_the_mean_of_the_floored_quarters():
    idx = pd.date_range("2026-06-10 12:00", periods=4, freq="15min", tz="Europe/Warsaw")
    p = hourly_export_price(pd.Series([0.4, -0.4, 0.8, 0.0], index=idx))
    assert p.tolist() == pytest.approx([0.3] * 4)


def test_negative_energy_cost_is_credited_in_cash():
    """Second review, point 9: a month with a negative energy cost (dynamic tariff) leaves the deposit untouched."""
    idx = pd.DatetimeIndex(["2026-05-10 12:00", "2026-06-10 12:00"])
    flows = pd.DataFrame({"import_kwh": [0.0, 10.0], "export_kwh": [100.0, 0.0]}, index=idx)
    tariff = ImportTariff(energy_price=pd.Series([0.5, -0.1], index=idx), distribution_variable=0.0)
    june = settle(flows, pd.Series(0.5, index=idx), tariff).iloc[1]
    assert june["energy_cost"] == pytest.approx(-1.0)
    assert june["deposit_used"] == 0.0 and june["energy_paid_cash"] == pytest.approx(-1.0)
    assert june["deposit_balance"] == pytest.approx(100 * 0.5 * 1.23)


def test_settle_rejects_missing_prices():
    idx = pd.date_range("2026-06-10 12:00", periods=4, freq="15min")
    flows = pd.DataFrame({"import_kwh": 0.0, "export_kwh": 1.0}, index=idx)
    with pytest.raises(ValueError, match="NaN"):
        settle(flows, pd.Series([0.5, np.nan, 0.5, 0.5], index=idx), ImportTariff(0.6, 0.4))


def test_steady_state_reads_twelve_expired_lots():
    """With the deposit assigned in the next month, the marginal value of every calendar month is still defined."""
    idx = pd.date_range("2025-12-01", "2026-11-30 23:45", freq="15min", tz="Europe/Warsaw")
    summer = idx.month.isin([4, 5, 6, 7, 8, 9])
    g = pd.DataFrame({"import_kwh": np.where(summer, 0.0, 0.3), "export_kwh": np.where(summer, 0.5, 0.0)}, index=idx)
    ss = ev.steady_state(g, pd.Series(0.4, index=idx), ImportTariff(0.6, 0.4), NetBillingRules())
    lam = ss["lambda_by_month"]
    assert sorted(lam.index) == list(range(1, 13)) and not lam.isna().any()
    assert set(np.round(lam.unique(), 4)) <= {1.0, round(0.30 / 1.23, 4)}


def test_marginal_value_of_an_open_lot_is_nan():
    idx = pd.DatetimeIndex(["2026-06-10 12:00"])
    bill = settle(pd.DataFrame({"import_kwh": [0.0], "export_kwh": [10.0]}, index=idx), pd.Series(0.5, index=idx),
                  ImportTariff(0.6, 0.0))
    assert marginal_deposit_value(bill).isna().all()


def test_cache_refuses_runs_of_other_code(tmp_path):
    """Second review, point 4."""
    cache = tmp_path / "cache_x"
    ev._open_cache(cache)
    assert (cache / "FINGERPRINT").read_text().strip() == ev.code_fingerprint()
    ev._open_cache(cache)  # same code: fine
    (cache / "FINGERPRINT").write_text("0000\n")
    with pytest.raises(RuntimeError, match="other code"):
        ev._open_cache(cache)
    bare = tmp_path / "cache_y"
    bare.mkdir()
    (bare / "h01_C1.pkl").write_bytes(b"")
    with pytest.raises(RuntimeError, match="without a code fingerprint"):
        ev._open_cache(bare)


def test_empty_pse_reply_is_not_cached(tmp_path, monkeypatch):
    """Second review, point 11: a day not yet published is fetched again next time."""
    monkeypatch.setattr(data, "_get_all", lambda *a, **k: [])
    import datetime as dt

    frame = data._pse_day("rce-pln", "dtime", "business_date", dt.date(2026, 12, 13), tmp_path)
    assert frame.empty and not any(tmp_path.rglob("*.csv"))


def test_optimum_skips_missing_capacities():
    """Second review, point 13: a capacity without a run is not chosen."""
    rows = [{"household": "h", "pv_sizing": 1.0, "controller": "C1", "model": "m", "scenario": "s",
             "valuation": "none", "years": 10, "capacity_kwh": k, "a": a, "b": k, "pv_kwp": 4.0}
            for k, a in ((2.5, np.nan), (10.0, 3000.0))]
    o = ev.NpvTable(pd.DataFrame(rows)).optimum(100.0).iloc[0]
    assert o["k_opt"] == 10.0 and o["npv_opt"] == pytest.approx(2000.0)


def test_capacity_fee_follows_the_import_tier():
    """Second corrections, design 9 (URE 2026 rates, VAT added)."""
    from rcebattery.tariffs import capacity_fee_yearly

    assert capacity_fee_yearly(499.0) == pytest.approx(12 * 4.29 * 1.23)
    assert capacity_fee_yearly(500.0) == pytest.approx(12 * 10.31 * 1.23)
    assert capacity_fee_yearly(1200.0) == pytest.approx(12 * 10.31 * 1.23)
    assert capacity_fee_yearly(1200.5) == pytest.approx(12 * 17.18 * 1.23)
    assert capacity_fee_yearly(2800.0) == pytest.approx(12 * 17.18 * 1.23)
    assert capacity_fee_yearly(2801.0) == pytest.approx(12 * 24.05 * 1.23)


def test_steady_state_bill_includes_the_capacity_fee():
    from rcebattery.tariffs import capacity_fee_yearly

    idx = pd.date_range("2025-12-01", "2026-11-30 23:45", freq="15min", tz="Europe/Warsaw")
    g = pd.DataFrame({"import_kwh": 0.05, "export_kwh": 0.0}, index=idx)  # 1,752 kWh a year
    ss = ev.steady_state(g, pd.Series(0.4, index=idx), ImportTariff(0.6, 0.4), NetBillingRules())
    assert ss["capacity_fee_pln"] == pytest.approx(capacity_fee_yearly(1752.0))
    assert ss["cost_pln"] == pytest.approx(1752.0 * 1.0 + capacity_fee_yearly(1752.0))
