"""Checks for the review of 2026-12-11 (results/review/answers.md): quantities behind questions 1-3, 7-8, 10-11, 13,
23, 30-32. Run: PYTHONPATH=. python analysis/review_checks.py [workers]. Writes results/review/checks.json."""

import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery import controllers
from rcebattery import evaluate as ev
from rcebattery.controllers import Battery, Site, greedy, grid_flows
from rcebattery.data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, _local_days, c3_mpc, load_profiles, previous_runs
from rcebattery.plant import DEVICES, execute
from rcebattery.tariffs import ImportTariff, NetBillingRules, settle

CFG = ev.Config()
OUT = Path("results/review")
CASES = ((10.0, 5.0), (2.5, 1.25))  # capacity, power (0.5C as in H3)


def setup(all_households: bool):
    prices = rce(*ev.PERIOD)
    weather = open_meteo_tilted(ev.LAT, ev.LON, *ev.PERIOD)
    pv = hold_steps(pv_from_weather(weather, scale=ev.PV_SCALE), prices.index)
    fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                            prices.index, ev.PV_SCALE)
    sample = list(pd.read_csv("results/backtest_stage2/c3_sample.csv")["household"])
    htw = htw_households(Path("data/htw/csv_1min.zip"))
    inputs = ev.build_inputs(htw if all_households else htw[sample], prices, pv)
    return inputs, fc, sample


def deficit_stats(inputs: dict) -> dict:
    """Share of scored quarter-hours, and of house deficit energy, above the battery's power per step; also on the
    seven-day mean load the planner sees (PV forecast taken as actual PV here, which only lowers the count)."""
    out = {}
    for z in CFG.pv_sizings:
        rows = []
        for name, df in inputs.items():
            win = ev._window(df.index)
            kwp = round(z * df.loc[win, "load_kwh"].sum() / 1000.0, 1)
            pv, load = (df["pv_kwh"] * kwp).to_numpy(), df["load_kwh"].to_numpy()
            d = np.maximum(load - pv, 0.0)[win]
            day, slot, _ = _local_days(df.index)
            prof = load_profiles(load, day, slot)[day, slot]
            d_f = np.maximum(prof - pv, 0.0)[win]
            for cap, pw in ((2.5, 1.25), (5.0, 2.5), (7.5, 3.75), (10.0, 5.0), (20.0, 10.0)):
                p = pw * 0.25
                rows.append({"household": name, "cap": cap, "steps_over": float((d > p + 1e-9).mean()),
                             "energy_over": float(d[d > p + 1e-9].sum() / max(d.sum(), 1e-9)),
                             "forecast_steps_over": float((d_f > p + 1e-9).mean()),
                             "power_above_2_2x_pv": bool(pw > 2.2 * kwp + 1e-9)})
        t = pd.DataFrame(rows)
        out[f"pv{z:g}"] = {f"{cap:g} kWh": {"median share of steps with deficit > P": round(g["steps_over"].median(), 4),
                                            "median share of deficit energy in those steps":
                                                round(g["energy_over"].median(), 4),
                                            "median share of steps, 7-day-mean forecast > P":
                                                round(g["forecast_steps_over"].median(), 4),
                                            "households breaking 2.2x PV power": int(g["power_above_2_2x_pv"].sum())}
                           for cap, g in t.groupby("cap")}
    return out


def _bill(d, flows, tariff, rules, net=False):
    g = grid_flows(flows, net=False).loc[ev._window(d.index)]  # gross per step (second review, point 3)
    if net:
        m = np.minimum(g["import_kwh"], g["export_kwh"])
        g = g.assign(import_kwh=g["import_kwh"] - m, export_kwh=g["export_kwh"] - m)
    return ev.steady_state(g, d.loc[ev._window(d.index), "rce"], tariff, rules)


def _net(d, flows, cap, c0_cost, tariff, rules):
    win = ev._window(d.index)
    first = int(np.argmax(win))
    soc0 = float(flows["soc"].iloc[first - 1]) / cap
    a = ev._ageing(flows, win, cap, soc0, [ev.HEADLINE])[0]
    cost = _bill(d, flows, tariff, rules)["cost_pln"]
    ageing = cap * CFG.replacement_cost_per_kwh * a["fade_pp_per_year"] / 100.0 / CFG.end_of_life_fade
    return {"saving": c0_cost - cost, "net": c0_cost - cost - ageing}


def household(args):
    name, df, fc = args
    done = OUT / f"household_{name}.json"
    if done.exists():  # resume after an interrupted run
        return json.loads(done.read_text())
    res = _household(name, df, fc)
    done.write_text(json.dumps(res, indent=1, default=float))
    return res


def _household(name, df, fc):
    tariff = ImportTariff(energy_price=CFG.energy_price, distribution_variable=CFG.distribution)
    rules = NetBillingRules()
    imp_p = tariff.marginal_price(df.index)
    wear = CFG.wear_cost(ev.HEADLINE)
    month_of = df.index.month
    dev = DEVICES[ev.EVAL_DEVICE]
    kwp = round(1.0 * df.loc[ev._window(df.index), "load_kwh"].sum() / 1000.0, 1)
    d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
    site = Site(export_cap_kw=kwp)
    c0 = ev.no_battery(d, site)
    c0_cost = _bill(d, c0, tariff, rules)["cost_pln"]
    res = {"household": name}
    for cap, pw in CASES:
        bat = Battery(capacity_kwh=cap, power_kw=pw, soc_min=CFG.soc_min, soc_initial=CFG.soc_min)
        c1 = greedy(d, bat, site, dev)
        sc = _bill(d, c1, tariff, rules)
        lam = sc["lambda_by_month"].fillna(1.0)
        res[f"C1 {cap:g}"] = _net(d, c1, cap, c0_cost, tariff, rules)
        hull_flag = controllers.CAP_DEFICIT_IN_HULL  # restored below (second review, point 2)
        for fixed in (False, True):
            controllers.CAP_DEFICIT_IN_HULL = fixed
            tag = "fixed" if fixed else "as run"
            star = ev._cstar(d, bat, site, imp_p, lam, tariff, rules, wear, month_of)
            res[f"C* {cap:g} {tag}"] = _net(d, star, cap, c0_cost, tariff, rules)
            c3b = c3_mpc(d, bat, site, dev, imp_p.to_numpy(float), lam, wear, fc, kwp,
                         **ev.c5_options({}, CFG))
            res[f"C3b {cap:g} {tag}"] = _net(d, c3b, cap, c0_cost, tariff, rules)
            if cap == 10.0 and not fixed:
                for label, fl in (("C1", c1), ("C*", star), ("C3b", c3b)):
                    g = grid_flows(fl, net=False).loc[ev._window(d.index)]
                    both = np.minimum(g["import_kwh"], g["export_kwh"])
                    stby = fl.loc[ev._window(d.index), "standby"]
                    pvx = fl.loc[ev._window(d.index), "pv_exp"] > 1e-9
                    res[f"netting {label}"] = {
                        "steps with import and export": float((both > 1e-9).mean()),
                        "kWh both ways": float(both.sum()),
                        "bill gross minus netted": float(_bill(d, fl, tariff, rules)["cost_pln"]
                                                         - _bill(d, fl, tariff, rules, net=True)["cost_pln"]),
                        "standby kWh while PV exports": float(stby[pvx].sum()),
                        "standby kWh": float(stby.sum())}
        controllers.CAP_DEFICIT_IN_HULL = hull_flag
    # Q8: does C*'s deposit iteration settle within two plans? (10 kWh, as run)
    bat = Battery(capacity_kwh=10.0, power_kw=5.0, soc_min=CFG.soc_min, soc_initial=CFG.soc_min)
    lam = _bill(d, greedy(d, bat, site, dev), tariff, rules)["lambda_by_month"].fillna(1.0)
    full = np.maximum(d["rce"], 0.0) * rules.correction_factor
    lams, costs = [lam], []
    for _ in range(5):
        price = pd.Series(lams[-1].reindex(month_of).to_numpy(), index=d.index) * full
        plan = controllers.perfect_foresight(d, bat, site, imp_p, price, wear_cost_per_kwh=wear)
        sc = _bill(d, execute(d, plan, bat, site, dev), tariff, rules)
        costs.append(round(sc["cost_pln"], 1))
        lams.append(sc["lambda_by_month"].fillna(1.0))
    res["C* lambda passes"] = {"months below 1 per pass": [int((x < 1).sum()) for x in lams],
                               "cost per pass": costs}
    # Q32: the third steady-state year shifted by calendar years instead of 730 days
    win = ev._window(d.index)
    g = grid_flows(greedy(d, bat, site, dev)).loc[win]
    r = d.loc[win, "rce"]
    def by_years(x, k):  # calendar years added in UTC (no DST ambiguity), back to local time
        return x.set_axis((x.index.tz_convert("UTC") + pd.DateOffset(years=k)).tz_convert(x.index.tz))

    parts = [by_years(g, k) for k in range(3)]
    prices = [by_years(r, k) for k in range(3)]
    flows = pd.concat(parts)
    flows = flows[~flows.index.duplicated()]
    pr = pd.concat(prices)
    pr = pr[~pr.index.duplicated()]
    bill = settle(flows, pr, tariff, rules)
    res["leap shift"] = {"cost as run": ev.steady_state(g, r, tariff, rules)["cost_pln"],
                         "cost shifted by calendar years": float(bill.iloc[-12:]["cash_paid"].sum())}
    return res


def main(workers: int = 2) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    out = {}
    inputs, fc, sample = setup(all_households=True)
    out["deficit above battery power (74 households)"] = deficit_stats(inputs)
    # Q13: households whose C1 ledger forfeits deposit (lambda < 1 in some month) in the test year
    s1 = pd.read_csv("results/backtest_stage1/runs.csv")
    c1 = s1[(s1["controller"] == "C1") & (s1["device"] == ev.EVAL_DEVICE)]
    out["C1 forfeits deposit (share of 74 households)"] = {
        f"pv{z:g}": round(float((g["forfeited_pln"] > 0.5).mean()), 3) for z, g in c1.groupby("pv_sizing")}
    # Q30: rerun one cached H3 job and compare with the cache
    name = sample[0]
    fresh = ev.run_household_h3(name, inputs[name], fc, "C1")
    cached = pickle.loads((Path("data/cache_h3") / f"{name}_C1.pkl").read_bytes())
    fr, cr = pd.DataFrame(fresh[0]), pd.DataFrame(cached[0])
    key = ["pv_sizing", "capacity_kwh", "controller"]
    m = fr.merge(cr, on=key, suffixes=("_new", "_cache"))
    out["cache check (H3, C1, one household)"] = {
        "household": name, "rows": len(m),
        "max abs cost difference, PLN": float((m["cost_pln_new"] - m["cost_pln_cache"]).abs().max())}
    # Q1-3, 7-8, 10-11, 32 on five sample households at PV 1.0
    pick = sample[::5][:5]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        per = list(pool.map(household, [(h, inputs[h], fc) for h in pick]))
    out["households run"] = pick
    out["per household"] = per
    (OUT / "checks.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
