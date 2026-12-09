# rce-home-battery

Does a home LFP battery pay for a Polish prosumer in net-billing, who sells at the quarter-hour market price RCE,
once the battery's ageing is priced? And how should it be run and sized?

Status: **scaffold and ageing field check; no backtest yet.** The research design, hypotheses and data sources
were fixed in [PLAN.md](PLAN.md) before any data were downloaded. The first check is done: the ageing model against
home storage in the field ([results/fieldcheck/summary.md](results/fieldcheck/summary.md)).

## What is implemented

| module | content | tested |
|---|---|---|
| `tariffs.py` | net-billing deposit: RCE x 1.23, zero for negative RCE, 12-month FIFO expiry, refund cap; energy vs distribution charges; deposit shadow price | yes |
| `controllers.py` | C0 no battery, C1 greedy self-consumption, C* perfect-foresight LP (HiGHS) rolling by day; export cap of the 2.2x rule | yes |
| `ageing.py` | NREL BLAST-Lite LFP models (vendored in `_blast/`, BSD-3) with `lab`, `pack` and field-fitted scalars; wear cost per kWh for the optimiser; a quick rainflow-and-Miner model with illustrative parameters for tests | yes |
| `fieldcheck.py` | C1 on 74 HTW households with PVGIS PV, aged over 10 years, compared with field data | yes (synthetic); full run needs the HTW zip |
| `economics.py` | NPV with replacement at a state-of-health threshold | yes |
| `data.py` | PSE API v2 (`rce-pln`, `his-wlk-cal`), Open-Meteo archive, PVGIS hourly PV, HTW Berlin load profiles; cached | parsing only, no live calls in tests |

## Ageing field check, in short

Under plain self-consumption (C1) the 74 households run 229 equivalent full cycles a year (median), as in the field.
The LFP cell models as identified in the lab lose about 1 point of capacity a year; home batteries in the field lose
2-3 (Figgener et al. 2024). The backtest therefore carries three scalar scenarios (`lab`, `pack`, `field`) for each
of two cell models. The models disagree on whether cycling or calendar ageing dominates, which moves the wear cost
of a discharged kWh by a factor of 2-3.

Next: forecast-driven controllers C2-C4, 2026 distribution tariffs, replacement cost scenarios, the walk-forward
backtest.

## Usage

```bash
pip install -e ".[dev]"
rcebat demo            # synthetic fortnight; tests the pipeline, not the hypotheses
rcebat fieldcheck --htw-zip path/to/csv_1min.zip   # about 10 minutes on two cores
pytest
ruff check .
```

## Data

PSE publishes no licence for its API data, so the repository does not contain them: they are downloaded at run time
into `data/` (ignored by git). Open-Meteo data are CC BY 4.0. The HTW Berlin load profiles (Tjaden et al. 2015) are
downloaded by hand from the HTW share named in `rcebattery/data.py` and are not redistributed; only per-household
summary statistics are in `results/`. PVGIS output is fetched and cached. `rcebattery/_blast` is NREL BLAST-Lite code
under BSD-3 (its LICENSE and NOTICE are kept). See PLAN.md for every source.

## Licence

MIT
