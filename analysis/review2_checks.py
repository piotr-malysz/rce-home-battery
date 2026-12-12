"""Checks for the second review of 2026-12-12 (results/review/answers_round2.md), points 5, 6, 8 and 9, on the five
test-sample households of the first review's checks, PV 1.0, 10 kWh, median device. Run from the repo root with
PYTHONPATH=.; writes results/review/checks_round2.json."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery import evaluate as ev
from rcebattery import mpc
from rcebattery.controllers import Site, greedy, perfect_foresight
from rcebattery.data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, c3_mpc, previous_runs
from rcebattery.plant import DEVICES, execute
from rcebattery.tariffs import ImportTariff, NetBillingRules, settle

CFG = ev.Config()
OUT = Path("results/review")
HOUSEHOLDS = ("h01", "h26", "h40", "h50", "h59")


def net(d, flows, c0_cost, tariff, rules, cap=10.0):
    win = ev._window(d.index)
    first = int(np.argmax(win))
    sc = ev._score(d, flows, tariff, rules)
    a = ev._ageing(flows, win, cap, float(flows["soc"].iloc[first - 1]) / cap, [ev.HEADLINE])[0]
    ageing = cap * CFG.replacement_cost_per_kwh * a["fade_pp_per_year"] / 100.0 / CFG.end_of_life_fade
    return {"bill": sc["cost_pln"], "saving": c0_cost - sc["cost_pln"], "ageing": ageing,
            "net": c0_cost - sc["cost_pln"] - ageing, "forfeited": sc["forfeited_pln"],
            "battery_export_kwh": sc["battery_export_kwh"]}


def household(args):
    name, df, fc = args
    tariff = ImportTariff(energy_price=CFG.energy_price, distribution_variable=CFG.distribution)
    rules = NetBillingRules()
    win = ev._window(df.index)
    kwp = round(df.loc[win, "load_kwh"].sum() / 1000.0, 1)
    d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
    site, dev = Site(export_cap_kw=kwp), DEVICES[ev.EVAL_DEVICE]
    bat = ev.make_battery(10.0, 5.0, kwp, CFG)
    imp = tariff.marginal_price(d.index)
    c0 = ev._score(d, ev.no_battery(d, site), tariff, rules)["cost_pln"]
    lam = ev.causal_lambda(name, kwp, bat)
    wear = CFG.wear_cost(ev.HEADLINE)
    res = {"household": name}
    # point 5: reserve over the whole horizon (as run) against the exports before the next planned charge
    flows = {}
    for tag, flag in (("as run", False), ("until next charge", True)):
        mpc.RESERVE_UNTIL_CHARGE = flag
        flows[tag] = c3_mpc(d, bat, site, dev, imp.to_numpy(float), lam, wear, fc, kwp, export_floor="import")
        res[f"C3b, reserve {tag}"] = net(d, flows[tag], c0, tariff, rules)
    mpc.RESERVE_UNTIL_CHARGE = False
    # point 8: battery export under the export cap while PV is curtailed; PV charging and battery export together
    f = flows["as run"].loc[win]
    both = (f["dis_exp"] > 1e-9) & (f["curt"] > 1e-9)
    chex = (f["pv_ch"] > 1e-9) & (f["dis_exp"] > 1e-9)
    res["C3b export while PV curtailed"] = {"steps": int(both.sum()), "curtailed kWh": float(f.loc[both, "curt"].sum()),
                                          "battery export kWh in them": float(f.loc[both, "dis_exp"].sum())}
    res["C3b PV charge and battery export in one step"] = {
        "steps": int(chex.sum()), "kWh exported": float(f.loc[chex, "dis_exp"].sum()),
        "kWh charged": float(f.loc[chex, "pv_ch"].sum())}
    # point 6: C* passes scored by bill alone (as run) and by bill plus headline ageing
    full_value = np.maximum(d["rce"], 0.0) * rules.correction_factor
    lam_c1 = ev._score(d, greedy(d, bat, site, dev), tariff, rules)["_lambda_by_month"].fillna(1.0)
    passes, cur, tried = [], lam_c1, []
    for _ in range(ev.CSTAR_PASSES):
        price = pd.Series(cur.reindex(d.index.month).fillna(1.0).to_numpy(), index=d.index) * full_value
        plan = perfect_foresight(d, bat, site, imp, price, wear_cost_per_kwh=wear)
        ex = execute(d, plan, bat, site, dev)
        passes.append(net(d, ex, c0, tariff, rules))
        tried.append(cur)
        cur = ev._score(d, ex, tariff, rules)["_lambda_by_month"].fillna(1.0)
        if any(np.allclose(cur.to_numpy(), x.reindex(cur.index).fillna(1.0).to_numpy()) for x in tried):
            break
    by_bill = min(passes, key=lambda p: p["bill"])
    by_total = min(passes, key=lambda p: p["bill"] + p["ageing"])
    res["C* passes"] = {"bill": [round(p["bill"], 1) for p in passes], "ageing": [round(p["ageing"], 1) for p in passes],
                        "net chosen by bill": by_bill["net"], "net chosen by bill + ageing": by_total["net"]}
    # point 9: lowest monthly energy cost of grid-charging perfect foresight on the dynamic tariff
    dyn = ev.make_tariff("dynamic", d["rce"])
    site_g = Site(export_cap_kw=kwp, allow_grid_charging=True)
    star_g = ev._cstar_tariff(d, bat, site_g, dyn.marginal_price(d.index), lam_c1, dyn, rules, wear, False)
    bill = settle(ev.grid_flows(star_g).loc[win], d.loc[win, "rce"], dyn, rules)
    res["dynamic C*-g, lowest monthly energy cost"] = float(bill["energy_cost"].min())
    return res


def main(workers: int = 2) -> None:
    prices = rce(*ev.PERIOD)
    pv = hold_steps(pv_from_weather(open_meteo_tilted(ev.LAT, ev.LON, *ev.PERIOD), scale=ev.PV_SCALE), prices.index)
    fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                            prices.index, ev.PV_SCALE)
    inputs = ev.build_inputs(htw_households(Path("data/htw/csv_1min.zip"))[list(HOUSEHOLDS)], prices, pv)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        per = list(pool.map(household, [(h, inputs[h], fc) for h in HOUSEHOLDS]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "checks_round2.json").write_text(json.dumps(per, indent=1, default=float))
    print(json.dumps(per, indent=1, default=float))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
