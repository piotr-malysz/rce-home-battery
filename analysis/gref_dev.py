"""Reference SoC of C5's calendar cost from the development year (review of 2026-12-11, Q14). Run from the repo root
with PYTHONPATH=. after `rcebat dev-inputs`. C3b as corrected on 2026-12-11 (export floor at the import price,
marginal wear) on the ten development households of the C5 protocol, PV 1.0, 10 kWh, median device; prints the
median of their mean SoC over the development year and writes results/review/gref_dev.json."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from rcebattery import evaluate as ev
from rcebattery.controllers import Site, greedy
from rcebattery.data import hold_steps, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, c3_mpc, previous_runs
from rcebattery.plant import DEVICES
from rcebattery.tariffs import ImportTariff, NetBillingRules

CFG = ev.Config(pv_sizings=(1.0,))


def household(args):
    name, df, fc = args
    win = ev._window(df.index, ev.DEV_REPORT)
    kwp = round(df.loc[win, "load_kwh"].sum() / 1000.0, 1)
    d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
    bat = ev.make_battery(CFG.battery_kwh, CFG.battery_kw, kwp, CFG)
    site, dev = Site(export_cap_kw=kwp), DEVICES[ev.EVAL_DEVICE]
    tariff = ImportTariff(energy_price=CFG.energy_price, distribution_variable=CFG.distribution)
    imp = tariff.marginal_price(d.index).to_numpy(float)
    lam = ev._score(d, greedy(d, bat, site, dev), tariff, NetBillingRules(), ev.DEV_REPORT)["_lambda_by_month"]
    flows = c3_mpc(d, bat, site, dev, imp, lam.fillna(1.0), CFG.wear_cost(ev.HEADLINE), fc, kwp,
                   **ev.c5_options({}, CFG))
    return name, float((flows.loc[win, "soc"] / bat.capacity_kwh).mean())


def main(workers: int = 2) -> None:
    prices = rce(*ev.DEV_PERIOD)
    pv = hold_steps(pv_from_weather(open_meteo_tilted(ev.LAT, ev.LON, *ev.DEV_PERIOD), scale=ev.PV_SCALE),
                    prices.index)
    fc = PvForecaster.build(previous_runs(Path("data/open-meteo/prevruns_dev_52.23_21.01_t35_az0.json")), pv,
                            prices.index, ev.PV_SCALE)
    dev_inputs = ev._dev_inputs()
    households = [h.strip() for h in Path("results/c5_dev/summary.md").read_text().split("Households: ")[1]
                  .split("\n")[0].split(",")]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        res = dict(pool.map(household, [(h, dev_inputs[h], fc) for h in households]))
    out = {"households": res, "median mean SoC": float(np.median(list(res.values())))}
    Path("results/review/gref_dev.json").write_text(json.dumps(out, indent=1))
    print(out["median mean SoC"])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
