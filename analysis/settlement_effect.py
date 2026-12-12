"""Second corrections (PLAN.md, "Second corrections, design"): what each settlement correction does on its own. Five
households of the review checks, PV 1.0, 10 kWh, median device, G11, headline ageing. C0, C1, C3b (export floor at
the import price) and C* under five settlements: round 1 (netting per quarter-hour, deposit usable from the export
month, no capacity charge), hourly balancing only, next-month deposit only, capacity charge tiers only, and all three
(round 2). The planners' export price follows the netting (hourly mean under hourly balancing); deposit values are
re-learnt under each settlement. The MPC reserve fix is on throughout. Run from the repo root with PYTHONPATH=.; writes results/review/settlement_effect.json and .md."""

import functools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery import evaluate as ev
from rcebattery import mpc
from rcebattery.controllers import Site, greedy
from rcebattery.data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, c3_mpc, previous_runs
from rcebattery.plant import DEVICES, execute
from rcebattery.tariffs import ImportTariff, NetBillingRules

CFG = ev.Config()
OUT = Path("results/review")
HOUSEHOLDS = ("h01", "h26", "h40", "h50", "h59")
VARIANTS = {"round 1": ("step", False, False), "hourly balancing only": ("hour", False, False),
            "next-month deposit only": ("step", True, False), "capacity charge only": ("step", False, True),
            "all three (round 2)": ("hour", True, True)}


def net(d, flows, c0_cost, tariff, rules, cap=10.0):
    win = ev._window(d.index)
    first = int(np.argmax(win))
    sc = ev._score(d, flows, tariff, rules)
    out = {"bill": sc["cost_pln"], "saving": c0_cost - sc["cost_pln"], "forfeited": sc["forfeited_pln"],
           "capacity_fee": sc["capacity_fee_pln"],
           "import_kwh": sc["import_kwh"], "export_kwh": sc["export_kwh"]}
    if cap > 0:
        soc0 = float(flows["soc"].iloc[first - 1]) / cap if first > 0 else CFG.soc_min
        fade = ev._ageing(flows, win, cap, soc0, [ev.HEADLINE])[0]["fade_pp_per_year"]
        ageing = cap * CFG.replacement_cost_per_kwh * fade / 100.0 / CFG.end_of_life_fade
        out.update(ageing=ageing, net=out["saving"] - ageing, battery_export_kwh=sc["battery_export_kwh"])
    return out


def household(args):
    name, df, fc = args
    tariff = ImportTariff(energy_price=CFG.energy_price, distribution_variable=CFG.distribution)
    win = ev._window(df.index)
    kwp = round(df.loc[win, "load_kwh"].sum() / 1000.0, 1)
    d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
    site, dev = Site(export_cap_kw=kwp), DEVICES[ev.EVAL_DEVICE]
    bat = ev.make_battery(10.0, 5.0, kwp, CFG)
    imp = tariff.marginal_price(d.index)
    wear = CFG.wear_cost(ev.HEADLINE)
    c0_flows, c1_flows = ev.no_battery(d, site), greedy(d, bat, site, dev)
    res = {"household": name, "pv_kwp": kwp}
    for label, (netting, next_month, fee) in VARIANTS.items():
        rules = NetBillingRules(netting=netting, deposit_next_month=next_month)
        ev.CAPACITY_FEE_TIERS = fee
        ev.NetBillingRules = functools.partial(NetBillingRules, netting=netting, deposit_next_month=next_month)
        mpc.HOURLY_EXPORT_PRICE = netting == "hour"
        c0 = ev._score(d, c0_flows, tariff, rules)["cost_pln"]
        lam = ev.causal_lambda(name, kwp, bat)  # C1's development-year ledger under this settlement
        c3b = c3_mpc(d, bat, site, dev, imp.to_numpy(float), lam, wear, fc, kwp, export_floor="import")
        lam_c1 = ev._score(d, c1_flows, tariff, rules)["_lambda_by_month"]
        plan, _ = ev.cstar_plan(d, bat, site, imp, lam_c1, tariff, rules, wear, cfg=CFG)
        star = execute(d, plan, bat, site, dev)
        res[label] = {"C0": net(d, c0_flows, c0, tariff, rules, cap=0.0), "C1": net(d, c1_flows, c0, tariff, rules),
                      "C3b": net(d, c3b, c0, tariff, rules), "C*": net(d, star, c0, tariff, rules),
                      "lambda below 1 (months, C1 dev year)": int((lam < 1).sum())}
    ev.NetBillingRules, mpc.HOURLY_EXPORT_PRICE, ev.CAPACITY_FEE_TIERS = NetBillingRules, True, True
    return res


def table(per: list[dict]) -> str:
    rows = []
    for label in VARIANTS:
        for c in ("C0", "C1", "C3b", "C*"):
            vals = pd.DataFrame([p[label][c] for p in per])
            rows.append({"settlement": label, "controller": c, "bill": vals["bill"].median(),
                         "net": vals["net"].median() if "net" in vals else np.nan,
                         "forfeited": vals["forfeited"].median(), "import kWh": vals["import_kwh"].median(),
                         "export kWh": vals["export_kwh"].median()})
    t = pd.DataFrame(rows)
    lines = ["| settlement | controller | bill | net value | forfeited | import kWh | export kWh |", "|---" * 7 + "|"]
    for r in t.itertuples():
        net_s = "-" if np.isnan(r.net) else f"{r.net:+,.0f}"
        lines.append(f"| {r.settlement} | {r.controller} | {r.bill:,.0f} | {net_s} | {r.forfeited:,.0f} | "
                     f"{r._6:,.0f} | {r._7:,.0f} |")
    return "\n".join(lines)


def main(workers: int = 2) -> None:
    prices = rce(*ev.PERIOD)
    pv = hold_steps(pv_from_weather(open_meteo_tilted(ev.LAT, ev.LON, *ev.PERIOD), scale=ev.PV_SCALE), prices.index)
    fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                            prices.index, ev.PV_SCALE)
    inputs = ev.build_inputs(htw_households(Path("data/htw/csv_1min.zip"))[list(HOUSEHOLDS)], prices, pv)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        per = list(pool.map(household, [(h, inputs[h], fc) for h in HOUSEHOLDS]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "settlement_effect.json").write_text(json.dumps(per, indent=1, default=float))
    md = (f"# Settlement corrections one at a time\n\n{__doc__.split('Run from')[0].strip()}\n\nMedians over the five "
          f"households, PLN/yr (bill: steady-state cash; net value: saving over C0 minus headline ageing).\n\n"
          f"{table(per)}\n")
    (OUT / "settlement_effect.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
