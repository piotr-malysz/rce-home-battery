import numpy as np
import pandas as pd
import pytest

from rcebattery.ageing import cell_temperature, half_cycles, life_at, naumann_life, simulate_life
from rcebattery.cli import synthetic
from rcebattery.controllers import Battery, Site, greedy, grid_flows, perfect_foresight
from rcebattery.plant import DEVICES, Device, execute

# Path and reference values from TUM simses 2.1.1 (DegradationModel with SonyLFPCalendarDegradation and
# SonyLFPCyclicDegradation, stepped through the same SoC samples at 25 C, dt = 900 s), computed on 2026-12-09.
SYN = np.r_[0.2, np.tile(np.r_[np.linspace(0.2, 0.9, 9)[1:], np.full(4, 0.9), np.linspace(0.9, 0.2, 9)[1:],
                              np.full(4, 0.2)], 60)]
SIMSES_CAL, SIMSES_CYC, SIMSES_FEC = 0.009137931833918226, 0.008430260330058302, 41.65


def test_naumann_reproduces_simses_reference():
    years = (SYN.size - 1) * 900.0 / (365 * 86400.0)
    r = life_at(naumann_life(SYN, 900.0, 25.0, years), years)
    assert r["calendar_fade"] == pytest.approx(SIMSES_CAL, rel=1e-9)
    assert r["cycle_fade"] == pytest.approx(SIMSES_CYC, rel=1e-9)
    hc = half_cycles(SYN, 900.0)
    assert hc["fec"].sum() == pytest.approx(SIMSES_FEC)


def test_half_cycles_ignore_rests_and_measure_depth_and_rate():
    soc = np.array([0.5, 0.5, 0.6, 0.7, 0.7, 0.8, 0.6, 0.6, 0.4, 0.5])
    hc = half_cycles(soc, 900.0)
    assert list(hc["dod"].round(6)) == [0.3, 0.4]  # 0.5 -> 0.8 (rest skipped), 0.8 -> 0.4; last rise still open
    assert hc["c_rate"].iloc[0] == pytest.approx(0.3 / 0.75)  # three moving steps of 15 minutes
    assert hc["end"].tolist() == [5, 8]


def test_naumann_scalar_scales_loss_exactly_and_heat_ages_faster():
    soc = np.r_[0.5, np.full(96 * 30, 0.5)]
    base = life_at(naumann_life(soc, 900.0, 20.0, 1.0), 1.0)["fade"]
    assert life_at(naumann_life(soc, 900.0, 20.0, 1.0, 2.0), 1.0)["fade"] == pytest.approx(2 * base)
    assert life_at(naumann_life(soc, 900.0, 35.0, 1.0), 1.0)["fade"] > base
    with pytest.raises(ValueError):
        simulate_life(soc, 900.0, 20.0, 1.0, model="nmc")


def test_cell_temperature_relaxes_to_steady_rise():
    p = np.full(96 * 5, 2.0)  # 2 kW through the cells for five days
    t = cell_temperature(p, 10.0, 20.0, 900.0)
    assert t.shape == (p.size + 1,) and t[0] == 20.0
    assert t[-1] == pytest.approx(20.0 + 0.025 * 2000.0 / 8.0, rel=1e-3)  # loss / hA at steady state
    assert np.all(np.diff(t) >= 0)
    assert np.allclose(cell_temperature(np.zeros(4), 10.0, 18.0, 900.0), 18.0)


def test_device_inverse_and_measured_points():
    d = Device(p0_w=50.0, standby_w=0.0, eta_cell_discharge=1.0)
    for ac_w, eta in ((100.0, 0.66), (500.0, 0.90), (10_000.0, 0.978)):  # HTW 2026 points of the fitted device
        assert ac_w / (d.discharge_dc_kwh(ac_w / 1000 * 0.25) / 0.25 * 1000) == pytest.approx(eta, abs=0.006)
    for dc in (0.05, 0.2, 1.5):  # 0.05 kWh in 15 minutes = 200 W, above the 50 W fixed loss
        assert d.discharge_dc_kwh(d.max_discharge_ac_kwh(dc)) == pytest.approx(dc)
    assert d.max_discharge_ac_kwh(0.012 * 0.25 / 1000 * 1000) == 0.0  # 12 W available < 50 W fixed loss


def test_lossless_device_equals_planning_model_and_standby_is_metered():
    df = synthetic(days=7)
    battery, site = Battery(capacity_kwh=8.0, power_kw=4.0), Site(export_cap_kw=8.0)
    plain = greedy(df, battery, site)
    same = Device(p0_w=0.0, standby_w=0.0, k1=0.0, k2_per_w=0.0, eta_charge=0.95, eta_cell_discharge=0.95)
    on_device = greedy(df, battery, site, same)
    pd.testing.assert_frame_equal(on_device[plain.columns], plain, atol=1e-9)
    with_standby = greedy(df, battery, site, Device(p0_w=0.0, standby_w=20.0, k1=0.0, k2_per_w=0.0,
                                                    eta_cell_discharge=0.95))
    idle = int((with_standby["standby"] > 0).sum())
    extra = (grid_flows(with_standby, net=False)["import_kwh"].sum()
             - grid_flows(plain, net=False)["import_kwh"].sum())  # gross: standby is metered as import
    assert idle > 0 and extra == pytest.approx(idle * 0.020 * 0.25)


@pytest.mark.parametrize("name", list(DEVICES))
def test_devices_keep_balances_and_cost_energy(name):
    df = synthetic(days=7)
    battery, site = Battery(capacity_kwh=8.0, power_kw=4.0), Site(export_cap_kw=8.0)
    f = greedy(df, battery, site, DEVICES[name])
    assert np.allclose(f["pv_load"] + f["pv_ch"] + f["pv_exp"] + f["curt"], df["pv_kwh"])
    assert np.allclose(f["pv_load"] + f["dis_load"] + f["imp"], df["load_kwh"])
    assert f["soc"].min() >= battery.e_min - 1e-9 and f["soc"].max() <= battery.e_max + 1e-9
    plain_imp = grid_flows(greedy(df, battery, site), net=False)["import_kwh"].sum()
    assert grid_flows(f, net=False)["import_kwh"].sum() > plain_imp


def test_execute_reproduces_a_plan_on_a_lossless_device_and_clips_on_a_lossy_one():
    df = synthetic(days=3)
    battery, site = Battery(capacity_kwh=8.0, power_kw=4.0), Site(export_cap_kw=8.0)
    price = pd.Series(0.9, index=df.index)
    plan = perfect_foresight(df, battery, site, price, df["rce"].clip(lower=0) * 1.23)
    same = Device(p0_w=0.0, standby_w=0.0, k1=0.0, k2_per_w=0.0, eta_charge=0.95, eta_cell_discharge=0.95)
    real = execute(df, plan, battery, site, same)
    assert np.allclose(real["soc"], plan["soc"], atol=1e-6)
    assert np.allclose(grid_flows(real)["import_kwh"], grid_flows(plan)["import_kwh"], atol=1e-6)
    lossy = execute(df, plan, battery, site, DEVICES["worst"])
    assert lossy["soc"].min() >= battery.e_min - 1e-9
    assert np.allclose(lossy["pv_load"] + lossy["dis_load"] + lossy["imp"], df["load_kwh"])
    assert (lossy["dis_load"] + lossy["dis_exp"]).sum() < (plan["dis_load"] + plan["dis_exp"]).sum()


def test_lp_serves_the_house_first_even_when_export_pays_more_than_import():
    df = synthetic(days=3)
    battery, site = Battery(capacity_kwh=8.0, power_kw=4.0), Site(export_cap_kw=8.0)
    plan = perfect_foresight(df, battery, site, pd.Series(0.5, index=df.index), pd.Series(1.5, index=df.index))
    assert np.allclose(plan["pv_load"], np.minimum(df["pv_kwh"], df["load_kwh"]))
    deficit = df["load_kwh"] - plan["pv_load"]
    p_bat = 4.0 * 0.25
    assert (deficit * plan["dis_exp"] <= (p_bat - deficit) * plan["dis_load"] + 1e-7).all()
    assert plan["dis_exp"].sum() > 0  # exporting still pays, within what the physics allows
