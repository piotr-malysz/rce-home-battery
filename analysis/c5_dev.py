"""C5, development run (PLAN.md, "C5: priced calendar ageing and delayed charging, design"). Run from the repo root with PYTHONPATH=.
after the development data are cached; writes results/c5_dev/."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery import evaluate as ev
from rcebattery.ageing import SCALAR_SCENARIOS, cell_temperature, life_at, simulate_life  # noqa: F401
from rcebattery.controllers import Battery, Site, greedy, no_battery, perfect_foresight
from rcebattery.data import hold_steps, htw_households, map_profiles, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, c1_delayed, c3_mpc, previous_runs
from rcebattery.plant import DEVICES, execute
from rcebattery.tariffs import ImportTariff, NetBillingRules

PERIOD = ("2024-08-01", "2025-09-30")
REPORT = ("2024-10-01", "2025-09-30")
CFG = ev.Config(pv_sizings=(1.0,))
WEAR = CFG.wear_cost(ev.HEADLINE)
VARIANTS = {
    "D0": {},
    "D1": {"calendar_scale": 1.0},
    "D1h": {"calendar_scale": 0.5},
    "D2": {"calendar_scale": 1.0, "charge_free": False},
}


def household(args):
    name, df, fc = args
    win = ev._window(df.index, REPORT)
    first = int(np.argmax(win))
    kwp = round(1.0 * df.loc[win, "load_kwh"].sum() / 1000.0, 1)
    d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
    battery = Battery(capacity_kwh=CFG.battery_kwh, power_kw=CFG.battery_kw, soc_min=CFG.soc_min,
                      soc_initial=CFG.soc_min)
    site, dev = Site(export_cap_kw=kwp), DEVICES[ev.EVAL_DEVICE]
    tariff = ImportTariff(energy_price=CFG.energy_price, distribution_variable=CFG.distribution)
    rules = NetBillingRules()
    imp = tariff.marginal_price(d.index).to_numpy(float)
    month = d.index.tz_convert(ev.TZ).month.to_numpy()
    rows = []

    def score(label, flows):
        sc = ev._score(d, flows, tariff, rules, REPORT)
        lam = sc.pop("_lambda_by_month")
        soc0 = float(flows["soc"].iloc[first - 1]) / battery.capacity_kwh
        aged = ev._ageing(flows, win, battery.capacity_kwh, soc0, [ev.HEADLINE]) if label != "C0" else [
            {"fade_pp_per_year": 0.0, "efc_per_year": 0.0, "mean_soc": np.nan, "calendar_share": np.nan}]
        a = aged[0]
        ageing_cost = CFG.battery_kwh * CFG.replacement_cost_per_kwh * a["fade_pp_per_year"] / 100 / CFG.end_of_life_fade
        rows.append({"household": name, "controller": label, "cost_pln": sc["cost_pln"],
                     "battery_export_kwh": sc["battery_export_kwh"], "import_kwh": sc["import_kwh"],
                     "forfeited_pln": sc["forfeited_pln"], "efc": a["efc_per_year"], "mean_soc": a["mean_soc"],
                     "fade": a["fade_pp_per_year"], "calendar_share": a["calendar_share"],
                     "ageing_cost_pln": ageing_cost})
        return lam.fillna(1.0)

    score("C0", no_battery(d, site))
    lam_c1 = score("C1", greedy(d, battery, site, dev))
    value = lambda lam: lam.reindex(month).to_numpy() * 1.23 * np.maximum(d["rce"].to_numpy(), 0.0)  # noqa: E731
    lam = lam_c1
    for _ in range(2):
        plan = perfect_foresight(d, battery, site, pd.Series(imp, index=d.index), pd.Series(value(lam), index=d.index),
                                 wear_cost_per_kwh=WEAR)
        new = ev._score(d, execute(d, plan, battery, site, dev), tariff, rules, REPORT)["_lambda_by_month"].fillna(1.0)
        if np.allclose(new.to_numpy(), lam.reindex(new.index).to_numpy()):
            break
        lam = new
    score("Cstar_head", execute(d, plan, battery, site, dev))
    for label, opts in VARIANTS.items():
        score(label, c3_mpc(d, battery, site, dev, imp, lam_c1, WEAR, fc, kwp, **ev.c5_options(opts, CFG)))
    score("C1d", c1_delayed(d, battery, site, dev, fc, kwp))
    return rows


def main(workers: int = 2) -> None:
    prices = rce(*PERIOD)
    weather = open_meteo_tilted(ev.LAT, ev.LON, *PERIOD)
    pv = hold_steps(pv_from_weather(weather, scale=ev.PV_SCALE), prices.index)
    fc = PvForecaster.build(previous_runs(Path("data/open-meteo/prevruns_dev_52.23_21.01_t35_az0.json")), pv,
                            prices.index, ev.PV_SCALE)
    load = htw_households(Path("data/htw/csv_1min.zip"))
    test = set(pd.read_csv("results/backtest_stage2/c3_sample.csv")["household"])
    others = load.sum().drop(labels=list(test)).sort_values()
    dev_households = list(others.index[0::5])
    loads = map_profiles(load[dev_households], prices.index)
    jobs = [(h, pd.DataFrame({"pv_kwh": pv.to_numpy(), "load_kwh": loads[h].to_numpy(), "rce": prices.to_numpy()},
                             index=prices.index), fc) for h in dev_households]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [r for rs in pool.map(household, jobs) for r in rs]
    r = pd.DataFrame(rows)
    r["net_pln"] = r["household"].map(r[r.controller == "C0"].set_index("household")["cost_pln"]) - r["cost_pln"] \
        - r["ageing_cost_pln"]
    out = Path("results/c5_dev")
    out.mkdir(parents=True, exist_ok=True)
    r.round(3).to_csv(out / "runs.csv", index=False)
    piv = r.pivot_table(index="household", columns="controller", values="net_pln")
    gain = piv.sub(piv["C1"], axis=0).drop(columns=["C0", "C1"])
    share = gain.div(gain["Cstar_head"], axis=0)
    table = pd.DataFrame({"net gain over C1, median": gain.median().round(0),
                          "households better off": (gain > 0).mean().round(2),
                          "share of C*'s gain": share.median().round(2),
                          "vs D0, median": gain.sub(gain["D0"], axis=0).median().round(0)})
    table = table.join(r.groupby("controller")[["battery_export_kwh", "import_kwh", "efc", "mean_soc", "fade",
                                                "calendar_share", "ageing_cost_pln"]].median().round(2))
    cost = r.pivot_table(index="household", columns="controller", values="cost_pln")
    age = r.pivot_table(index="household", columns="controller", values="ageing_cost_pln")
    table["bill gain over C1"] = (-cost.sub(cost["C1"], axis=0)).median().round(0)
    table["ageing saved vs C1"] = (-age.sub(age["C1"], axis=0)).median().round(0)
    (out / "summary.md").write_text("# C5, development run\n\nHouseholds: " + ", ".join(dev_households)
                                    + "\n\n" + table.to_string() + "\n")
    print(table.to_string())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
