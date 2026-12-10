"""Cost scenarios: G11 C3b and G12 C3b-g at 10 kWh on the test sample, re-planned with the low scenario's wear cost
(PLAN.md, "Cost scenarios, design"). Fills data/cache_costs; summarised by ``rcebat costs``."""

import sys
from pathlib import Path

import pandas as pd

from rcebattery import evaluate
from rcebattery.data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
from rcebattery.mpc import PvForecaster, previous_runs

LOW_WEAR = evaluate.Config().wear_cost(evaluate.HEADLINE) * 700.0 / 1400.0  # replacement cost 700 instead of 1 400

if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    prices = rce(*evaluate.PERIOD)
    weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
    pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
    fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                            prices.index, evaluate.PV_SCALE)
    sample = list(pd.read_csv("results/backtest_stage2/c3_sample.csv")["household"])
    inputs = evaluate.build_inputs(htw_households("data/htw/csv_1min.zip")[sample], prices, pv)
    jobs = [(h, t) for t in ("G12", "G11") for h in sample]
    evaluate.run_tariffs(inputs, fc, jobs, Path("data/cache_costs"), workers=workers, wear=LOW_WEAR,
                         only={"G11": ("C3b",), "G12": ("C3b-g",)})
    print(f"low wear {LOW_WEAR:.4f} PLN/kWh")
