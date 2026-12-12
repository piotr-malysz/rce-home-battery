import numpy as np
import pandas as pd
import pytest

from rcebattery.tariffs import ImportTariff, NetBillingRules, export_value, settle


def monthly_flows(months, import_kwh, export_kwh):
    idx = pd.DatetimeIndex([pd.Timestamp(f"{m}-15 12:00") for m in months])
    return pd.DataFrame({"import_kwh": import_kwh, "export_kwh": export_kwh}, index=idx)


def test_negative_rce_earns_nothing():
    v = export_value(pd.Series([-0.2, 0.0, 0.5]), pd.Series([1.0, 1.0, 2.0]), factor=1.23)
    assert np.allclose(v, [0.0, 0.0, 1.23])


def test_credit_uses_factor_and_pays_energy_not_distribution():
    flows = monthly_flows(["2026-06", "2026-07"], [0.0, 100.0], [200.0, 0.0])
    rce = pd.Series(0.5, index=flows.index)
    tariff = ImportTariff(energy_price=0.6, distribution_variable=0.4, fixed_monthly=10.0)
    bill = settle(flows, rce, tariff)
    june, july = bill.iloc[0], bill.iloc[1]
    assert june["deposit_credit"] == pytest.approx(200 * 0.5 * 1.23)
    assert june["cash_paid"] == pytest.approx(10.0)
    assert july["deposit_used"] == pytest.approx(60.0)  # energy cost only
    assert july["cash_paid"] == pytest.approx(0.0 + 40.0 + 10.0)
    assert july["deposit_balance"] == pytest.approx(123.0 - 60.0)


def test_credit_is_assigned_in_the_next_month():
    """Second corrections, design 2: June's credit cannot pay June's energy (it could in round 1)."""
    idx = pd.DatetimeIndex(["2026-06-10 12:00", "2026-06-20 20:00"])
    flows = pd.DataFrame({"import_kwh": [0.0, 100.0], "export_kwh": [200.0, 0.0]}, index=idx)
    rce = pd.Series(0.5, index=idx)
    tariff = ImportTariff(energy_price=0.6, distribution_variable=0.0)
    assert settle(flows, rce, tariff).iloc[0]["deposit_used"] == pytest.approx(0.0)
    assert settle(flows, rce, tariff, NetBillingRules(deposit_next_month=False)).iloc[0]["deposit_used"] == \
        pytest.approx(60.0)


def test_hourly_balancing_nets_import_and_export_within_the_hour():
    """Second corrections, design 1: export in one quarter offsets import in another quarter of the same hour; the
    net export is valued at each quarter's own max(RCE, 0) on a quarter of the amount."""
    idx = pd.date_range("2026-06-10 12:00", periods=8, freq="15min")
    flows = pd.DataFrame({"import_kwh": [1.0, 0, 0, 0, 0, 0, 0, 0], "export_kwh": [0, 2.0, 1.0, 0, 1.0, 0, 0, 0]},
                         index=idx)
    rce = pd.Series([0.4, 0.8, -0.4, 0.0, 0.2, 0.2, 0.2, 0.2], index=idx)
    tariff = ImportTariff(energy_price=0.6, distribution_variable=0.4)
    bill = settle(flows, rce, tariff).iloc[0]
    assert bill["energy_cost"] == pytest.approx(0.0)  # the 1 kWh import is netted inside hour 12
    # hour 12: net export 2 kWh -> 0.5 per quarter x (0.4 + 0.8 + 0 + 0); hour 13: 1 kWh x mean 0.2
    assert bill["deposit_credit"] == pytest.approx(1.23 * (0.5 * 1.2 + 1.0 * 0.2))
    step = settle(flows, rce, tariff, NetBillingRules(netting="step")).iloc[0]
    assert step["energy_cost"] == pytest.approx(0.6)
    assert step["deposit_credit"] == pytest.approx(1.23 * (2.0 * 0.8 + 1.0 * 0.2))


def test_oldest_credit_is_used_first_and_expires_after_12_months():
    months = [str(p) for p in pd.period_range("2025-01", "2026-02", freq="M")]
    export = [100.0] + [0.0] * (len(months) - 1)
    imports = [0.0] * len(months)
    imports[1] = 10.0  # 6 PLN of energy in February 2025
    flows = monthly_flows(months, imports, export)
    rce = pd.Series(1.0, index=flows.index)
    rules = NetBillingRules(refund_cap_share=0.30)
    bill = settle(flows, rce, ImportTariff(energy_price=0.6, distribution_variable=0.0), rules)
    assert bill.loc[pd.Period("2025-02"), "deposit_used"] == pytest.approx(6.0)
    # January 2025 credit (123), assigned in February, minus 6 used = 117 left; usable to January 2026, so it expires
    # at the start of February 2026, refund capped at 30% of 100
    assert bill.loc[pd.Period("2026-01"), "refund"] == pytest.approx(0.0)
    feb26 = bill.loc[pd.Period("2026-02")]
    assert feb26["refund"] == pytest.approx(30.0)
    assert feb26["forfeited"] == pytest.approx(87.0)
    assert feb26["deposit_balance"] == pytest.approx(0.0)


def test_dynamic_energy_price_series():
    idx = pd.date_range("2026-07-01", periods=4, freq="15min")
    flows = pd.DataFrame({"import_kwh": [1.0, 1.0, 0.0, 0.0], "export_kwh": 0.0}, index=idx)
    tariff = ImportTariff(energy_price=pd.Series([0.2, 0.8, 1.0, 1.0], index=idx), distribution_variable=0.1)
    bill = settle(flows, pd.Series(0.0, index=idx), tariff).iloc[0]
    # hourly balancing: the hour's 2 kWh split equally over its quarters, each priced at its own rate
    assert bill["energy_cost"] == pytest.approx(0.5 * (0.2 + 0.8 + 1.0 + 1.0))
    assert bill["distribution_cost"] == pytest.approx(0.2)
    per_step = settle(flows, pd.Series(0.0, index=idx), tariff, NetBillingRules(netting="step")).iloc[0]
    assert per_step["energy_cost"] == pytest.approx(1.0)


def test_deposit_shadow_price_counts_open_balance_at_refund_value():
    from rcebattery.tariffs import deposit_shadow_price

    flows = monthly_flows(["2026-06"], [0.0], [100.0])
    bill = settle(flows, pd.Series(1.0, index=flows.index), ImportTariff(energy_price=0.6, distribution_variable=0.0))
    # nothing used, 123 PLN open; the refund cap pays 30% of the 100 PLN export value, 30 PLN of 123
    assert deposit_shadow_price(bill) == pytest.approx(0.30 / 1.23)
