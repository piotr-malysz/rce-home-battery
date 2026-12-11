"""Command line.

``rcebat demo``        controllers on a synthetic fortnight (no downloads);
``rcebat fieldcheck``  ageing model against field benchmarks (needs the HTW zip; fetches PVGIS).
``rcebat backtest``    stage 1 backtest on quarter-hour RCE (needs the HTW zip; fetches PSE and Open-Meteo).
``rcebat backtest2``, ``c3b``, ``c4``, ``c5``  stage 2 and the revised controllers, scored once on the test sample.
``rcebat h3``          capacity sweep 0-20 kWh (C1 on all households, C3b on the test sample) and the H3 test.
``rcebat spread``      question 3: the RCE spread scaled down by 25 and 50 %, on the test sample.
``rcebat tariffs``     G12 and dynamic import tariffs (2026 rates) on the test sample.
``rcebat costs``       cost scenarios (fixed and per-kWh installed cost, finance) over the earlier runs.
``rcebat c1d``         delayed charging (C1d) across capacity, tariffs and cost.
``rcebat residual``    the NPV results with the residual value of the battery at the horizon (cached runs only).
``rcebat operators``   G11 and G12 per operator (rates and zone layouts), and the zone-layout tests.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import STEP_HOURS
from .ageing import ageing_summary
from .controllers import Battery, Site, greedy, grid_flows, linear_cost, no_battery, perfect_foresight
from .tariffs import ImportTariff, NetBillingRules, deposit_shadow_price, settle


def synthetic(days: int = 14, pv_kwp: float = 8.0, start: str = "2026-06-01") -> pd.DataFrame:
    """Illustrative inputs only: a clear-sky PV bell, a two-peak household load and an RCE that dips at noon."""
    idx = pd.date_range(start, periods=days * 96, freq="15min", tz="Europe/Warsaw")
    h = idx.hour + idx.minute / 60.0
    pv_kw = pv_kwp * 0.75 * np.clip(np.sin(np.pi * (h - 5.0) / 16.0), 0.0, None)
    load_kw = 0.3 + 0.8 * np.exp(-((h - 7.5) / 1.0) ** 2) + 1.5 * np.exp(-((h - 19.5) / 1.5) ** 2)
    rce = 0.45 - 0.50 * np.exp(-((h - 13.0) / 2.5) ** 2) + 0.75 * np.exp(-((h - 19.5) / 1.5) ** 2)
    return pd.DataFrame({"pv_kwh": pv_kw * STEP_HOURS, "load_kwh": load_kw * STEP_HOURS, "rce": rce}, index=idx)


def demo(capacity_kwh: float, wear_pln_per_kwh: float) -> pd.DataFrame:
    df = synthetic()
    tariff = ImportTariff(energy_price=0.62, distribution_variable=0.45)  # illustrative PLN/kWh
    rules = NetBillingRules()
    site = Site(export_cap_kw=8.0)
    battery = Battery(capacity_kwh=capacity_kwh, power_kw=min(5.0, 2.2 * site.export_cap_kw))
    imp_p = tariff.marginal_price(df.index)
    full_value = np.maximum(df["rce"], 0.0) * rules.correction_factor
    # The deposit only pays for energy, and what is not used within 12 months is refunded at most in part, so a
    # PLN of deposit can be worth less than a PLN. Iterate the LP on the deposit's realised value.
    shadow = 1.0
    for _ in range(5):
        star = perfect_foresight(df, battery, site, imp_p, shadow * full_value, wear_cost_per_kwh=wear_pln_per_kwh)
        new = deposit_shadow_price(settle(grid_flows(star), df["rce"], tariff, rules), rules)
        if abs(new - shadow) < 0.01:
            break
        shadow = new
    exp_p = shadow * full_value
    runs = {
        "C0 no battery": no_battery(df, site),
        "C1 greedy": greedy(df, battery, site),
        "C* perfect foresight": star,
    }
    rows = []
    for name, flows in runs.items():
        g = grid_flows(flows)
        bill = settle(g, df["rce"], tariff, rules)
        age = ageing_summary(flows, capacity_kwh if name != "C0 no battery" else 0.0)
        rows.append({"controller": name, "import_kwh": g["import_kwh"].sum(), "export_kwh": g["export_kwh"].sum(),
                     "linear_cost_pln": linear_cost(flows, imp_p, exp_p), "cash_paid_pln": bill["cash_paid"].sum(),
                     "efc": age["equivalent_full_cycles"], "fade_pct": 100 * age["total_fade"]})
    out = pd.DataFrame(rows).set_index("controller")
    out.attrs["deposit_shadow_price"] = shadow
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="rcebat")
    sub = parser.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="synthetic fortnight, illustrative numbers")
    d.add_argument("--capacity", type=float, default=10.0)
    d.add_argument("--wear", type=float, default=0.10, help="flat ageing cost inside the LP, PLN per kWh discharged")
    f = sub.add_parser("fieldcheck", help="C1 on HTW households with PVGIS PV, aged with BLAST-Lite")
    f.add_argument("--htw-zip", type=Path, required=True, help="csv_1min.zip from the HTW Berlin dataset")
    f.add_argument("--lat", type=float, default=52.23)
    f.add_argument("--lon", type=float, default=21.01)
    f.add_argument("--year", type=int, default=2010, help="weather year; the HTW profiles are from 2010")
    f.add_argument("--years", type=float, default=10, help="battery life simulated")
    f.add_argument("--households", type=int, default=0, help="use only the first N households (0 = all)")
    f.add_argument("--workers", type=int, default=2)
    f.add_argument("--out", type=Path, default=Path("results/fieldcheck"))
    b = sub.add_parser("backtest", help="stage 1: C0, C1, C* on quarter-hour RCE, 2025-10 to 2026-11")
    b.add_argument("--htw-zip", type=Path, required=True)
    b.add_argument("--households", type=int, default=0, help="use only the first N households (0 = all)")
    b.add_argument("--workers", type=int, default=2)
    b.add_argument("--out", type=Path, default=Path("results/backtest_stage1"))
    b2 = sub.add_parser("backtest2", help="stage 2: causal controllers C2 and C3 on the stage 1 inputs")
    b2.add_argument("--htw-zip", type=Path, required=True)
    b2.add_argument("--households", type=int, default=0, help="use only the first N households (0 = all)")
    b2.add_argument("--workers", type=int, default=2)
    b2.add_argument("--stage1", type=Path, default=Path("results/backtest_stage1"))
    b2.add_argument("--out", type=Path, default=Path("results/backtest_stage2"))
    b3 = sub.add_parser("c3b", help="the revised C3, scored once on the stage 2 test sample")
    b3.add_argument("--htw-zip", type=Path, required=True)
    b3.add_argument("--options", default="{}", help='JSON, e.g. {"terminal_value": 0.4, "nowcast": true}')
    b3.add_argument("--deposit", default="c1", choices=["c1", "own", "damped"])
    b3.add_argument("--workers", type=int, default=2)
    b3.add_argument("--stage1", type=Path, default=Path("results/backtest_stage1"))
    b3.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    b3.add_argument("--out", type=Path, default=Path("results/c3b_test"))
    b4 = sub.add_parser("c4", help="C4 (quantile forecasts), scored once on the stage 2 test sample; H1 and H2")
    b4.add_argument("--htw-zip", type=Path, required=True)
    b4.add_argument("--options", required=True, help="JSON options for mpc.c3_mpc, including export_floor")
    b4.add_argument("--workers", type=int, default=2)
    b4.add_argument("--stage1", type=Path, default=Path("results/backtest_stage1"))
    b4.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    b4.add_argument("--dev", type=Path, default=Path("results/c4_dev"))
    b4.add_argument("--out", type=Path, default=Path("results/c4_test"))
    b5 = sub.add_parser("c5", help="C5 (calendar ageing priced) and C1d (delayed charging), scored once; H6")
    b5.add_argument("--htw-zip", type=Path, required=True)
    b5.add_argument("--options", required=True, help='JSON, e.g. {"calendar_scale": 1.0}')
    b5.add_argument("--workers", type=int, default=2)
    b5.add_argument("--stage1", type=Path, default=Path("results/backtest_stage1"))
    b5.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    b5.add_argument("--dev", type=Path, default=Path("results/c5_dev"))
    b5.add_argument("--out", type=Path, default=Path("results/c5_test"))
    h3 = sub.add_parser("h3", help="capacity sweep 0-20 kWh: C1 on all households, C3b on the test sample; H3")
    h3.add_argument("--htw-zip", type=Path, required=True)
    h3.add_argument("--workers", type=int, default=2)
    h3.add_argument("--controllers", default="C1,C3b", help="C1 (all households) and/or C3b (test sample)")
    h3.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    h3.add_argument("--cache", type=Path, default=Path("data/cache_h3"), help="one pickle per household and controller")
    h3.add_argument("--out", type=Path, default=Path("results/h3"))
    h3.add_argument("--run-only", action="store_true", help="fill the cache, write nothing")
    sp = sub.add_parser("spread", help="question 3: RCE spread scaled down by 25 and 50 percent, test sample")
    sp.add_argument("--htw-zip", type=Path, required=True)
    sp.add_argument("--workers", type=int, default=2)
    sp.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    sp.add_argument("--h3-cache", type=Path, default=Path("data/cache_h3"), help="baseline C1 and C3b runs")
    sp.add_argument("--cache", type=Path, default=Path("data/cache_spread"))
    sp.add_argument("--out", type=Path, default=Path("results/spread"))
    sp.add_argument("--run-only", action="store_true", help="fill the cache, write nothing")
    tf = sub.add_parser("tariffs", help="G12 and dynamic import tariffs on the test sample")
    tf.add_argument("--htw-zip", type=Path, required=True)
    tf.add_argument("--workers", type=int, default=2)
    tf.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    tf.add_argument("--h3-cache", type=Path, default=Path("data/cache_h3"), help="baseline G11: C0, C1, C3b")
    tf.add_argument("--spread-cache", type=Path, default=Path("data/cache_spread"), help="baseline G11: C*")
    tf.add_argument("--cache", type=Path, default=Path("data/cache_tariffs"))
    tf.add_argument("--out", type=Path, default=Path("results/tariffs"))
    tf.add_argument("--run-only", action="store_true", help="fill the cache, write nothing")
    cd = sub.add_parser("c1d", help="C1d across capacity (74 households), tariffs and cost (test sample)")
    cd.add_argument("--htw-zip", type=Path, required=True)
    cd.add_argument("--workers", type=int, default=2)
    cd.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    cd.add_argument("--h3-cache", type=Path, default=Path("data/cache_h3"), help="C1, C3b and the C1d sweep")
    cd.add_argument("--spread-cache", type=Path, default=Path("data/cache_spread"))
    cd.add_argument("--tariff-cache", type=Path, default=Path("data/cache_tariffs"))
    cd.add_argument("--costs-cache", type=Path, default=Path("data/cache_costs"))
    cd.add_argument("--cache", type=Path, default=Path("data/cache_c1d_tariffs"), help="C1d under G12 and dynamic")
    cd.add_argument("--out", type=Path, default=Path("results/c1d"))
    cd.add_argument("--run-only", action="store_true", help="fill the caches, write nothing")
    op = sub.add_parser("operators", help="G11 and G12 per operator and the G12 zone-layout tests, test sample")
    op.add_argument("--htw-zip", type=Path, required=True)
    op.add_argument("--workers", type=int, default=2)
    op.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    op.add_argument("--tariff-cache", type=Path, default=Path("data/cache_tariffs"))
    op.add_argument("--c1d-cache", type=Path, default=Path("data/cache_c1d_tariffs"))
    op.add_argument("--cache", type=Path, default=Path("data/cache_operators"))
    op.add_argument("--layout-cache", type=Path, default=Path("data/cache_operator_layouts"))
    op.add_argument("--out", type=Path, default=Path("results/operators"))
    op.add_argument("--run-only", action="store_true", help="fill the caches, write nothing")
    rv = sub.add_parser("residual", help="NPV with residual value over the cached runs (no simulation)")
    rv.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    rv.add_argument("--h3-cache", type=Path, default=Path("data/cache_h3"))
    rv.add_argument("--spread-cache", type=Path, default=Path("data/cache_spread"))
    rv.add_argument("--tariff-cache", type=Path, default=Path("data/cache_tariffs"))
    rv.add_argument("--c1d-cache", type=Path, default=Path("data/cache_c1d_tariffs"))
    rv.add_argument("--costs-cache", type=Path, default=Path("data/cache_costs"))
    rv.add_argument("--out", type=Path, default=Path("results/residual"))
    co = sub.add_parser("costs", help="cost scenarios over the H3, tariff and low-wear runs (no simulation)")
    co.add_argument("--stage2", type=Path, default=Path("results/backtest_stage2"))
    co.add_argument("--h3-cache", type=Path, default=Path("data/cache_h3"))
    co.add_argument("--spread-cache", type=Path, default=Path("data/cache_spread"))
    co.add_argument("--tariff-cache", type=Path, default=Path("data/cache_tariffs"))
    co.add_argument("--cache", type=Path, default=Path("data/cache_costs"), help="low-wear reruns (analysis/cost_rerun.py)")
    co.add_argument("--out", type=Path, default=Path("results/costs"))
    dv = sub.add_parser("dev-inputs", help="households on the development year, for causal deposit values")
    dv.add_argument("--htw-zip", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.cmd == "dev-inputs":
        from . import evaluate

        evaluate.build_dev_inputs(args.htw_zip)
        print(f"wrote {evaluate.DEV_INPUTS}")
    elif args.cmd == "operators":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip)[sample], prices, pv)
        jobs, only = evaluate.operator_jobs(sample)
        lay_jobs = [(h, t) for t in evaluate.LAYOUT_TESTS for h in sample]
        lay_cfg = evaluate.Config(pv_sizings=(1.0,))
        lay = evaluate.run_tariffs(inputs, fc, lay_jobs, args.layout_cache, cfg=lay_cfg, workers=args.workers,
                                   only={t: ("C1d", "C3b-g") for t in evaluate.LAYOUT_TESTS})
        ops = evaluate.run_tariffs(inputs, fc, jobs, args.cache, workers=args.workers, only=only)
        if not args.run_only:
            base = evaluate.run_tariffs({}, None, [(h, "G12") for h in sample], args.tariff_cache)
            c1d = evaluate.run_tariffs({}, None, [(h, "G12") for h in sample], args.c1d_cache)
            base["runs"] = pd.concat([base["runs"], c1d["runs"][c1d["runs"]["controller"] == "C1d"]])
            base["paths"] = pd.concat([base["paths"], c1d["paths"][c1d["paths"]["controller"] == "C1d"]])
            evaluate.write_operators(ops, lay, base, args.out)
            print((args.out / "summary.md").read_text())
    elif args.cmd == "residual":
        import pandas as pd

        from . import evaluate

        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        everyone = sorted({p.stem.rsplit("_", 1)[0] for p in args.h3_cache.glob("*_C1d.pkl")})
        h3 = evaluate.run_h3({}, None, [(h, c) for h in everyone for c in ("C1", "C1d")]
                             + [(h, "C3b") for h in sample], args.h3_cache)
        tres = evaluate.run_tariffs({}, None, [(h, t) for t in evaluate.TARIFFS for h in sample], args.tariff_cache)
        c1d_t = evaluate.run_tariffs({}, None, [(h, t) for t in evaluate.TARIFFS for h in sample], args.c1d_cache)
        tres["runs"] = pd.concat([tres["runs"], c1d_t["runs"][c1d_t["runs"]["controller"] == "C1d"]],
                                 ignore_index=True)
        tres["paths"] = pd.concat([tres["paths"], c1d_t["paths"][c1d_t["paths"]["controller"] == "C1d"]],
                                  ignore_index=True)
        tres.update(sample=sample, h3=h3, spread=evaluate.run_spread({}, None, [(h, 1.0, (10.0,), False)
                                                                                for h in sample], args.spread_cache))
        low = evaluate.run_tariffs({}, None, [(h, t) for t in ("G12", "G11") for h in sample], args.costs_cache)
        evaluate.write_residual(h3, tres, low, sample, args.out)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "c1d":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip), prices, pv)
        everyone = sorted(inputs)
        evaluate.run_h3(inputs, fc, [(h, "C1d") for h in everyone], args.h3_cache, workers=args.workers)
        c1d_t = evaluate.run_tariffs(inputs, fc, [(h, t) for t in evaluate.TARIFFS for h in sample], args.cache,
                                     workers=args.workers, only={t: ("C1d",) for t in evaluate.TARIFFS})
        if not args.run_only:
            h3 = evaluate.run_h3({}, None, [(h, c) for h in everyone for c in ("C1", "C1d")]
                                 + [(h, "C3b") for h in sample], args.h3_cache)
            tres = evaluate.run_tariffs({}, None, [(h, t) for t in evaluate.TARIFFS for h in sample], args.tariff_cache)
            extra = c1d_t["runs"]["controller"] == "C1d"
            tres["runs"] = pd.concat([tres["runs"], c1d_t["runs"][extra]], ignore_index=True)
            tres["paths"] = pd.concat([tres["paths"], c1d_t["paths"][c1d_t["paths"]["controller"] == "C1d"]],
                                      ignore_index=True)
            tres.update(sample=sample, h3=h3, spread=evaluate.run_spread({}, None, [(h, 1.0, (10.0,), False)
                                                                                    for h in sample],
                                                                         args.spread_cache))
            low = evaluate.run_tariffs({}, None, [(h, t) for t in ("G12", "G11") for h in sample], args.costs_cache)
            evaluate.write_c1d(h3, tres, low, sample, args.out)
            print((args.out / "summary.md").read_text())
    elif args.cmd == "costs":
        import pandas as pd

        from . import evaluate

        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        everyone = sorted({p.stem.rsplit("_", 1)[0] for p in args.h3_cache.glob("*_C1.pkl")})
        h3 = evaluate.run_h3({}, None, [(h, "C1") for h in everyone] + [(h, "C3b") for h in sample], args.h3_cache)
        tres = evaluate.run_tariffs({}, None, [(h, t) for t in evaluate.TARIFFS for h in sample], args.tariff_cache)
        tres.update(sample=sample, h3=h3,
                    spread=evaluate.run_spread({}, None, [(h, 1.0, (10.0,), False) for h in sample], args.spread_cache))
        low = evaluate.run_tariffs({}, None, [(h, t) for t in ("G12", "G11") for h in sample], args.cache)
        evaluate.write_costs(h3, tres, low, args.out)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "tariffs":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip)[sample], prices, pv)
        jobs = [(h, t) for t in evaluate.TARIFFS for h in sample]
        res = evaluate.run_tariffs(inputs, fc, jobs, args.cache, workers=args.workers)
        if not args.run_only:
            res["sample"] = sample
            res["h3"] = evaluate.run_h3({}, None, [(h, c) for h in sample for c in ("C1", "C3b")], args.h3_cache)
            res["spread"] = evaluate.run_spread({}, None, [(h, 1.0, (10.0,), False) for h in sample],
                                                args.spread_cache)
            evaluate.write_tariffs(res, args.out)
            print((args.out / "summary.md").read_text())
    elif args.cmd == "spread":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip)[sample], prices, pv)
        jobs = [(h, f, evaluate.SPREAD_CAPACITIES, True) for f in evaluate.SPREAD_FACTORS for h in sample]
        jobs += [(h, 1.0, (10.0,), False) for h in sample]
        res = evaluate.run_spread(inputs, fc, jobs, args.cache, workers=args.workers)
        if not args.run_only:
            res["sample"] = sample
            res["baseline"] = evaluate.run_h3({}, None, [(h, c) for h in sample for c in ("C1", "C3b")], args.h3_cache)
            evaluate.write_spread(res, args.out)
            print((args.out / "summary.md").read_text())
    elif args.cmd == "h3":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        wanted = args.controllers.split(",")
        fc = None
        if "C3b" in wanted:
            fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                    prices.index, evaluate.PV_SCALE)
        load = htw_households(args.htw_zip)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(load, prices, pv)
        jobs = ([(h, "C1") for h in inputs] if "C1" in wanted else []) + \
               ([(h, "C3b") for h in sample] if "C3b" in wanted else [])
        res = evaluate.run_h3(inputs, fc, jobs, args.cache, workers=args.workers)
        if not args.run_only:
            res["sample"] = sample
            evaluate.write_h3(res, args.out)
            print((args.out / "summary.md").read_text())
    elif args.cmd == "c5":
        import json

        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip)[sample], prices, pv)
        res = evaluate.run_c5(inputs, fc, json.loads(args.options), sample, workers=args.workers)
        stage1 = {k: pd.read_csv(args.stage1 / f"{k}.csv") for k in ("runs", "ageing")}
        dev = (args.dev / "summary.md").read_text() if (args.dev / "summary.md").exists() else ""
        evaluate.write_c5(res, stage1, args.out, "\n## Development run (results/c5_dev)\n\n" + dev)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "c4":
        import json

        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        inputs = evaluate.build_inputs(htw_households(args.htw_zip)[sample], prices, pv)
        options = json.loads(args.options)
        if "scenarios" in options:
            options["scenarios"] = tuple(tuple(x) for x in options["scenarios"])
        res = evaluate.run_c4(inputs, fc, options, sample, workers=args.workers)
        stage1 = {k: pd.read_csv(args.stage1 / f"{k}.csv") for k in ("runs", "ageing")}
        stage2 = {k: pd.read_csv(args.stage2 / f"{k}.csv") for k in ("runs", "ageing")}
        dev = (args.dev / "summary.md").read_text() if (args.dev / "summary.md").exists() else ""
        evaluate.write_c4(res, stage1, stage2, args.out, "\n## Development run (results/c4_dev)\n\n" + dev)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "c3b":
        import json

        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        sample = list(pd.read_csv(args.stage2 / "c3_sample.csv")["household"])
        load = htw_households(args.htw_zip)[sample]
        inputs = evaluate.build_inputs(load, prices, pv)
        res = evaluate.run_c3b(inputs, fc, json.loads(args.options), args.deposit, sample, workers=args.workers)
        args.out.mkdir(parents=True, exist_ok=True)
        res["runs"].round(4).to_csv(args.out / "runs.csv", index=False)
        res["ageing"].round(5).to_csv(args.out / "ageing.csv", index=False)
        stage1 = {k: pd.read_csv(args.stage1 / f"{k}.csv") for k in ("runs", "ageing")}
        stage2 = {k: pd.read_csv(args.stage2 / f"{k}.csv") for k in ("runs", "ageing")}
        (args.out / "summary.md").write_text(evaluate.summary_c3b(res, stage1, stage2))
        print((args.out / "summary.md").read_text())
    elif args.cmd == "backtest2":
        import pandas as pd

        from . import evaluate
        from .data import CACHE, hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce
        from .mpc import PvForecaster, previous_runs

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        fc = PvForecaster.build(previous_runs(CACHE / "open-meteo" / "prevruns_52.23_21.01_t35_az0.json"), pv,
                                prices.index, evaluate.PV_SCALE)
        load = htw_households(args.htw_zip)
        if args.households:
            load = load.iloc[:, : args.households]
        inputs = evaluate.build_inputs(load, prices, pv)
        res = evaluate.run_stage2(inputs, fc, workers=args.workers)
        stage1 = {"runs": pd.read_csv(args.stage1 / "runs.csv"), "ageing": pd.read_csv(args.stage1 / "ageing.csv")}
        evaluate.write_stage2(res, stage1, evaluate.input_stats(inputs), args.out)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "backtest":
        from . import evaluate
        from .data import hold_steps, htw_households, open_meteo_tilted, pv_from_weather, rce

        prices = rce(*evaluate.PERIOD)
        weather = open_meteo_tilted(evaluate.LAT, evaluate.LON, *evaluate.PERIOD)
        pv = hold_steps(pv_from_weather(weather, scale=evaluate.PV_SCALE), prices.index)
        load = htw_households(args.htw_zip)
        if args.households:
            load = load.iloc[:, : args.households]
        inputs = evaluate.build_inputs(load, prices, pv)
        res = evaluate.run(inputs, workers=args.workers)
        evaluate.write(res, evaluate.input_stats(inputs), args.out)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "fieldcheck":
        from . import fieldcheck
        from .data import htw_households, pvgis_hourly, to_steps

        load = htw_households(args.htw_zip)
        if args.households:
            load = load.iloc[:, : args.households]
        pv = to_steps(pvgis_hourly(args.lat, args.lon, args.year), load.index)
        res = fieldcheck.run(load, pv, years=args.years, workers=args.workers)
        fieldcheck.write(res, args.out)
        print((args.out / "summary.md").read_text())
    elif args.cmd == "demo":
        table = demo(args.capacity, args.wear)
        with pd.option_context("display.float_format", "{:,.2f}".format, "display.width", 160,
                               "display.max_columns", 20):
            print(table)
        print(f"\nDeposit shadow price used by C*: {table.attrs['deposit_shadow_price']:.2f} PLN per PLN credited")
        print("\nSynthetic inputs and uncalibrated ageing parameters: the numbers test the pipeline, not the hypotheses.")


if __name__ == "__main__":
    main()
