"""Marginal against average cycle wear (review of 2026-12-11, questions 4-5). Run from the repo root with PYTHONPATH=.

For C1 at 10 kWh / 5 kW, PV 1.0, on five test-sample households: the ten-year cycle loss of each ageing model and
its elasticity to throughput, d ln(cycle loss) / d ln(EFC) at year 10. A planner that cycles a little more every day
raises the ten-year cycle loss by that elasticity times the average loss per cycle, so the marginal wear cost is the
average times the elasticity. Writes results/review/marginal_wear.json."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from rcebattery import STEP_HOURS
from rcebattery import evaluate as ev
from rcebattery.ageing import SCALAR_SCENARIOS, cell_temperature, simulate_life
from rcebattery.controllers import Site, greedy
from rcebattery.data import hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
from rcebattery.plant import DEVICES

CFG = ev.Config()


def elasticity(life: pd.DataFrame, at: float = 10.0) -> tuple[float, float]:
    """(elasticity of cycle loss to EFC at ``at`` years, average cycle loss per EFC at ``at`` years)."""
    i = int(np.argmin(np.abs(life["years"].to_numpy() - at)))
    j = int(np.argmin(np.abs(life["years"].to_numpy() - (at - 1.0))))
    c, e = life["cycle_loss"].to_numpy(), life["efc"].to_numpy()
    slope = (c[i] - c[j]) / (e[i] - e[j])
    return float(slope / (c[i] / e[i])), float(c[i] / e[i])


def main() -> None:
    prices = rce(*ev.PERIOD)
    pv = hold_steps(pv_from_weather(open_meteo_tilted(ev.LAT, ev.LON, *ev.PERIOD), scale=ev.PV_SCALE), prices.index)
    sample = list(pd.read_csv("results/backtest_stage2/c3_sample.csv")["household"])[::5][:5]
    inputs = ev.build_inputs(htw_households(Path("data/htw/csv_1min.zip"))[sample], prices, pv)
    out = {}
    for name, df in inputs.items():
        win = ev._window(df.index)
        kwp = round(df.loc[win, "load_kwh"].sum() / 1000.0, 1)
        d = df.assign(pv_kwh=df["pv_kwh"] * kwp)
        bat = ev.make_battery(10.0, 5.0, kwp, CFG)
        flows = greedy(d, bat, Site(export_cap_kw=kwp), DEVICES[ev.EVAL_DEVICE]).loc[win]
        soc = np.r_[CFG.soc_min, flows["soc"].to_numpy() / 10.0]
        cell_kw = (flows["pv_ch"] + flows["dis_load"]).to_numpy() / STEP_HOURS
        temp = ev.ROOM_C + cell_temperature(cell_kw, 10.0, 0.0, STEP_HOURS * 3600.0)
        for model, scen in (ev.HEADLINE, ev.HIGH):
            life = simulate_life(soc, STEP_HOURS * 3600.0, temp, 10.0, model, SCALAR_SCENARIOS[scen][model])
            el, avg = elasticity(life)
            out.setdefault(f"{model} {scen}", []).append({"household": name, "elasticity": el, "avg_per_efc": avg})
    summary = {k: {"median elasticity": float(np.median([r["elasticity"] for r in v])),
                   "median average fade per EFC": float(np.median([r["avg_per_efc"] for r in v])), "households": v}
               for k, v in out.items()}
    Path("results/review").mkdir(parents=True, exist_ok=True)
    Path("results/review/marginal_wear.json").write_text(json.dumps(summary, indent=1))
    for k, v in summary.items():
        print(k, round(v["median elasticity"], 3), f"{v['median average fade per EFC']:.2e}")


if __name__ == "__main__":
    main()
