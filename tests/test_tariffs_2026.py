import numpy as np
import pandas as pd
import pytest

from rcebattery.controllers import Battery, Site, perfect_foresight
from rcebattery.evaluate import steady_state
from rcebattery.mpc import DynamicImport
from rcebattery.tariffs import (
    DYNAMIC_ADDER,
    G12_DISTRIBUTION,
    G12_ENERGY,
    ImportTariff,
    NetBillingRules,
    day_ahead_hourly,
    tariff_dynamic,
    tariff_g12,
)


def test_g12_zones_and_rates():
    idx = pd.date_range("2026-03-02", periods=96, freq="15min", tz="Europe/Warsaw")
    t = tariff_g12(idx).marginal_price(idx)
    cheap, dear = G12_ENERGY[1] + G12_DISTRIBUTION[1], G12_ENERGY[0] + G12_DISTRIBUTION[0]
    for hour, want in ((0, cheap), (5, cheap), (6, dear), (12, dear), (13, cheap), (14, cheap), (15, dear),
                       (21, dear), (22, cheap)):
        assert t.iloc[hour * 4] == pytest.approx(want)
    assert dear == pytest.approx(1.1503) and cheap == pytest.approx(0.609)


def test_dynamic_tariff_uses_the_hourly_mean_and_passes_negative_prices():
    idx = pd.date_range("2026-05-03 12:00", periods=8, freq="15min", tz="Europe/Warsaw")
    rce = pd.Series([-0.2, -0.1, 0.0, 0.1, 0.4, 0.4, 0.4, 0.4], index=idx)
    hourly = day_ahead_hourly(rce)
    assert np.allclose(hourly.to_numpy(), [-0.05] * 4 + [0.4] * 4)
    e = tariff_dynamic(rce).energy_price_series(idx)
    assert e.iloc[0] == pytest.approx(1.23 * (-0.05 + DYNAMIC_ADDER))
    dyn = DynamicImport(np.full(8, 0.3), DYNAMIC_ADDER)
    assert dyn(np.array([0.4]), np.array([5]))[0] == pytest.approx(0.3 + 1.23 * (0.4 + DYNAMIC_ADDER))


def test_steady_state_with_a_constant_series_tariff_equals_the_scalar_tariff():
    idx = pd.date_range("2026-01-01", "2026-12-31 23:45", freq="15min", tz="Europe/Warsaw")
    rng = np.random.default_rng(1)
    grid = pd.DataFrame({"import_kwh": rng.uniform(0, 0.3, idx.size), "export_kwh": rng.uniform(0, 0.2, idx.size)},
                        index=idx)
    rce = pd.Series(rng.normal(0.4, 0.2, idx.size), index=idx)
    scalar = ImportTariff(energy_price=0.62, distribution_variable=0.40)
    series = ImportTariff(energy_price=pd.Series(0.62, index=idx), distribution_variable=pd.Series(0.40, index=idx))
    a, b = steady_state(grid, rce, scalar, NetBillingRules()), steady_state(grid, rce, series, NetBillingRules())
    assert a["cost_pln"] == pytest.approx(b["cost_pln"])


def test_perfect_foresight_charges_from_the_grid_at_night_and_never_exports_when_forbidden():
    idx = pd.date_range("2026-01-12", periods=96 * 2, freq="15min", tz="Europe/Warsaw")
    df = pd.DataFrame({"pv_kwh": 0.0, "load_kwh": 0.15, "rce": 1.5}, index=idx)  # dear evening exports tempt it
    t = tariff_g12(idx)
    b = Battery(capacity_kwh=10, power_kw=5, soc_min=0.05, soc_initial=0.05)
    out = perfect_foresight(df, b, Site(export_cap_kw=3, allow_grid_charging=True), t.marginal_price(idx),
                            df["rce"] * 1.23, wear_cost_per_kwh=0.188, battery_export=False)
    assert out["grid_ch"].sum() > 5.0
    assert out["dis_exp"].sum() == pytest.approx(0.0, abs=1e-9)
    cheap = np.isin(idx.hour, [22, 23, 0, 1, 2, 3, 4, 5, 13, 14])
    assert out.loc[~cheap, "grid_ch"].sum() == pytest.approx(0.0, abs=1e-6)


def test_operator_g12_layouts_rates_and_winter_clock():
    from rcebattery.tariffs import OPERATORS, g12_cheap_layout, tariff_g11_operator, tariff_g12, tariff_g12_operator

    idx = pd.date_range("2026-01-01", "2026-12-31 23:45", freq="15min", tz="Europe/Warsaw")
    assert np.allclose(tariff_g12_operator(idx, None).marginal_price(idx), tariff_g12(idx).marginal_price(idx))
    hours = lambda mask, month: sorted(set(idx[mask & (idx.month == month)].hour))  # noqa: E731
    night = [0, 1, 2, 3, 4, 5, 22, 23]
    assert hours(g12_cheap_layout(idx, "pge"), 7) == sorted(night + [15, 16])
    assert hours(g12_cheap_layout(idx, "pge"), 1) == sorted(night + [13, 14])
    assert hours(g12_cheap_layout(idx, "standard", "winter"), 7) == [0, 1, 2, 3, 4, 5, 6, 14, 15, 23]
    assert hours(g12_cheap_layout(idx, "standard", "winter"), 1) == sorted(night + [13, 14])
    # totals against published 2026 figures: Tauron G11 0.974, G12 1.077 / 0.636 PLN/kWh gross
    assert tariff_g11_operator("Tauron").marginal_price(idx[:1]).iloc[0] == pytest.approx(0.974, abs=1e-3)
    g12 = tariff_g12_operator(idx, "Tauron").marginal_price(idx)
    assert g12.max() == pytest.approx(1.077, abs=1e-3) and g12.min() == pytest.approx(0.636, abs=1e-3)
    assert set(OPERATORS) == {"PGE", "Tauron", "Enea", "Energa", "Stoen"}
