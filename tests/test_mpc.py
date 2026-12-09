import numpy as np
import pandas as pd
import pytest

from rcebattery.cli import synthetic
from rcebattery.controllers import Battery, Site, greedy, grid_flows
from rcebattery.mpc import AVAILABILITY_H, PvForecaster, c2_rule, c3_mpc, load_profiles
from rcebattery.plant import DEVICES


def _setup(days=10):
    df = synthetic(days=days)
    df.index = df.index.tz_convert("Europe/Warsaw")
    return df, Battery(capacity_kwh=8.0, power_kw=4.0, soc_initial=0.05), Site(export_cap_kw=8.0)


def _perfect_pv(df, kwp):
    n = len(df)
    raw = np.vstack([df["pv_kwh"].to_numpy() / kwp] * 3)
    hour_start = df.index.tz_convert("UTC").floor("h")
    day = ((pd.DatetimeIndex(df.index.tz_convert("Europe/Warsaw").date) - pd.Timestamp(df.index[0].date())).days
           ).to_numpy()
    return PvForecaster(index=df.index, raw=raw, bias=np.ones((3, day.max() + 1)),
                        valid_end_h=(hour_start.as_unit("ns").asi8 // 3_600_000_000_000 + 1).astype(float), day=day[:n])


def test_c2_without_a_reachable_threshold_is_c1():
    df, battery, site = _setup()
    dev = DEVICES["median"]
    c2 = c2_rule(df, battery, site, dev, np.zeros(len(df)), threshold=np.inf)
    c1 = greedy(df, battery, site, dev)
    pd.testing.assert_frame_equal(c2[c1.columns], c1, atol=1e-9)


def test_c2_exports_only_in_the_window_when_the_value_is_high():
    df, battery, site = _setup()
    value = np.where(df.index.hour == 19, 2.0, 0.1)
    f = c2_rule(df, battery, site, DEVICES["median"], value, threshold=1.0)
    exported = f["dis_exp"] > 1e-9
    assert exported.any() and set(df.index[exported].hour) == {19}
    assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])


def test_forecaster_uses_only_runs_out_by_decision_time_and_past_bias():
    df, _, _ = _setup(days=3)
    fc = _perfect_pv(df, 1.0)
    fc.raw[0] *= 10.0  # mark lead 1
    fc.raw[1] *= 100.0  # mark lead 2
    t = 40  # 10:00 local on day one
    steps = np.arange(t, len(df))
    got = fc.forecast(t, steps)
    lead = np.ceil((fc.valid_end_h[steps] - df.index[t].value / 3.6e12 + AVAILABILITY_H) / 24.0).clip(1, 3)
    want = np.select([lead == 1, lead == 2], [fc.raw[0, steps], fc.raw[1, steps]], fc.raw[2, steps])
    assert np.allclose(got, want)
    assert (lead >= 1).all() and (lead == 1).any() and (lead == 2).any()


def test_load_profile_uses_previous_days_only():
    day = np.repeat(np.arange(10), 96)
    slot = np.tile(np.arange(96), 10)
    load = day.astype(float)  # day d has load d everywhere
    prof = load_profiles(load, day, slot)
    assert prof[8, 0] == pytest.approx(np.mean(np.arange(1, 8)))  # days 1-7


def test_c3_keeps_balances_and_beats_c1_on_this_fortnight():
    df, battery, site = _setup(days=14)
    dev = DEVICES["median"]
    imp = np.full(len(df), 1.02)
    f = c3_mpc(df, battery, site, dev, imp, pd.Series(1.0, index=range(1, 13)), 0.0, _perfect_pv(df, 1.0), 1.0)
    assert np.allclose(f["pv_load"] + f["pv_ch"] + f["pv_exp"] + f["curt"], df["pv_kwh"])
    assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])
    assert f["soc"].min() >= battery.e_min - 1e-9 and f["soc"].max() <= battery.e_max + 1e-9
    value = np.maximum(df["rce"], 0) * 1.23

    def cost(fl):
        g = grid_flows(fl)
        return float((g["import_kwh"] * 1.02 - g["export_kwh"] * value).sum())

    assert cost(f) <= cost(greedy(df, battery, site, dev)) + 1e-6


def test_lp_options_terminal_value_and_export_cap():
    from rcebattery.controllers import _lp_window

    df, battery, site = _setup(days=2)
    n = len(df)
    args = (df["pv_kwh"].to_numpy(), df["load_kwh"].to_numpy(), np.full(n, 1.02),
            np.maximum(df["rce"].to_numpy(), 0) * 1.23, battery, site, 4.0, 0.19)
    plain = _lp_window(*args)
    kept = _lp_window(*args, terminal_value=2.0)
    no_export = _lp_window(*args, dis_exp_max=np.zeros(n))
    assert kept[-1, 8] >= plain[-1, 8] - 1e-9 and kept[-1, 8] > battery.e_min + 1e-6
    assert np.allclose(no_export[:, 5], 0.0)


def test_c3_export_floor_blocks_battery_export():
    df, battery, site = _setup(days=7)
    f = c3_mpc(df, battery, site, DEVICES["median"], np.full(len(df), 1.02), pd.Series(1.0, index=range(1, 13)), 0.0,
               _perfect_pv(df, 1.0), 1.0, export_floor=np.inf, nowcast=True, terminal_value=0.4)
    assert np.allclose(f["dis_exp"], 0.0)
    assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])


def test_load_quantiles_and_scenario_lp_share_the_hour_end_soc():
    from rcebattery.controllers import _lp_window
    from rcebattery.mpc import _scenario_plan, load_quantile_profiles

    day = np.repeat(np.arange(20), 96)
    slot = np.tile(np.arange(96), 20)
    load = (day % 4).astype(float)  # cycles 0, 1, 2, 3
    q90 = load_quantile_profiles(load, day, slot, 0.9)
    assert q90[16, 0] == pytest.approx(np.quantile(np.arange(2, 16) % 4, 0.9))

    df, battery, site = _setup(days=2)
    n = len(df)
    pv, ld = df["pv_kwh"].to_numpy(), df["load_kwh"].to_numpy()
    args = (np.full(n, 1.02), np.maximum(df["rce"].to_numpy(), 0) * 1.23, battery, site, 2.0, 0.19, 0.0, None)
    plans = _scenario_plan([pv * 0.5, pv, pv * 1.5], [ld * 1.3, ld, ld * 0.7], [0.25, 0.5, 0.25], *args, 3)
    assert plans.shape == (3, n, 9)
    assert np.allclose(plans[:, 3, 8], plans[0, 3, 8])  # same SoC at the end of the first hour
    def cost(x):  # objective of one window: imports, exports, wear
        return float((x[:, 6] * 1.02).sum() - (x[:, 2] * args[1]).sum() - (x[:, 5] * (args[1] - 0.19)).sum()
                     + 0.19 * x[:, 4].sum())

    single = _lp_window(pv, ld, *args)
    assert cost(_scenario_plan([pv], [ld], [1.0], *args, 3)[0]) == pytest.approx(cost(single), abs=1e-6)


def test_c4_guard_bands_and_scenarios_run_and_balance():
    df, battery, site = _setup(days=7)
    fc = _perfect_pv(df, 1.0)
    fc.ratio_q = np.tile([0.5, 0.8, 1.0, 1.1, 1.3], (fc.bias.shape[1], 1))
    common = (df, battery, site, DEVICES["median"], np.full(len(df), 1.02), pd.Series(1.0, index=range(1, 13)),
              0.19, fc, 1.0)
    for opts in ({"pv_quantile": 0.25, "load_quantile": 0.75},
                 {"scenarios": ((0.25, 0.1, 0.9), (0.5, 0.5, 0.5), (0.25, 0.9, 0.1))}):
        f = c3_mpc(*common, export_floor=1.21, **opts)
        assert np.allclose(f["pv_load"] + f["pv_ch"] + f["pv_exp"] + f["curt"], df["pv_kwh"])
        assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])
        assert f["soc"].min() >= battery.e_min - 1e-9
