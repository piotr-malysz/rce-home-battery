# rce-home-battery

Does a home LFP battery pay for a Polish prosumer in net-billing, who sells at the quarter-hour market price RCE,
once the battery's ageing is priced? And how should it be run and sized?

Status: **scaffold and evaluation model checked against field data; no backtest yet.** The research design, hypotheses and data sources
were fixed in [PLAN.md](PLAN.md) before any data were downloaded. The first check is done: the ageing model against
home storage in the field ([results/fieldcheck/summary.md](results/fieldcheck/summary.md)).

## What is implemented

| module | content | tested |
|---|---|---|
| `tariffs.py` | net-billing deposit: RCE x 1.23, zero for negative RCE, 12-month FIFO expiry, refund cap; energy vs distribution charges; deposit shadow price | yes |
| `controllers.py` | C0 no battery, C1 greedy self-consumption, C* perfect-foresight LP (HiGHS) rolling by day; export cap of the 2.2x rule; PV and battery serve the house first | yes |
| `plant.py` | the installation the controllers run on: part-load discharge losses (Schmidt-Sauer form) and standby, three device archetypes from the HTW Stromspeicher-Inspektion 2026; executes any controller's setpoints | yes |
| `ageing.py` | three LFP ageing models: Naumann et al. as published (checked against TUM simses) and two NREL BLAST-Lite models (vendored in `_blast/`, BSD-3), each with `lab`, `pack` and field-fitted scalars; cell temperature with self-heating (lumped thermal model); wear cost per kWh for the optimiser; a quick rainflow-and-Miner model for tests | yes |
| `fieldcheck.py` | C1 on 74 HTW households with PVGIS PV, aged over 10 years, compared with field data | yes (synthetic); full run needs the HTW zip |
| `economics.py` | NPV with replacement at a state-of-health threshold | yes |
| `data.py` | PSE API v2 (`rce-pln`, `his-wlk-cal`), Open-Meteo archive, PVGIS hourly PV, HTW Berlin load profiles; cached | parsing only, no live calls in tests |

## Field check of the evaluation model, in short

Under plain self-consumption (C1) the 74 households run 234 equivalent full cycles a year (median), as in the
field. The Naumann et al. LFP model as published loses 2.1 points of capacity a year over 8 years, inside the 2-3
points home batteries lose in the field (Figgener et al. 2024); the NREL BLAST-Lite models lose about 1 point and
need a fitted factor of about 3.5. The Naumann model is the headline, the other eight model-and-scenario
combinations are reported beside it. Standby and part-load losses of the inverter take 2-32 % of the battery's
saving, depending on the device, so every result also carries three device archetypes.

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
