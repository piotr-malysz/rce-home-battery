# rce-home-battery

Does a home LFP battery pay for a Polish prosumer in net-billing, who sells at the quarter-hour market price RCE,
once the battery's ageing is priced? And how should it be run and sized?

**Answer: no, not at 2026 market prices (1,500-3,000 PLN per kWh installed).** The bill saving does not cover the
ageing, whatever the controller, tariff, operator area or subsidy. The edge where it comes close is a cheap battery
added to an existing hybrid inverter, with the PME2 subsidy, on the G12 tariff with night-rate grid charging.

## Key results

Backtest of 74 household load profiles on quarter-hour RCE from December 2025 to November 2026; 10 kWh battery,
median household, headline ageing model, PLN a year. PV sized at 1.0 [1.5] kWp per MWh of annual load.

| Measure | Result |
|---|---|
| Self-consumption (C1): bill saving / ageing cost / net | 836 / 1,251 / **-430** [-470] |
| Gain over C1, net of ageing: perfect foresight (C\*) | +388 [+260] |
| Gain over C1: forecast-driven MPC with an export floor (C3b) | +272 [+124], 87 % of C\*'s gain |
| Gain over C1: delayed charging rule (C1d) | +181 [+159] |
| Battery price at which a battery breaks even, C1 / C3b | 680 [910] / 1,100 [1,140] PLN/kWh |
| Best tariff without a battery | G12 for every household |
| Best option with a battery: G12 with night-rate grid charging | **-204** [-363] a year |
| Break-even with an existing hybrid inverter (2,000 PLN fixed cost) | 425 PLN/kWh, 623 with PME2 |

Hypotheses, each registered before its test: H1 (control beats self-consumption) holds at PV 1.0, not at 1.5;
H2 (quantile over point forecasts) does not; H3 (pricing ageing shrinks the optimal battery) does not; H4 (calendar
ageing is at least 30 % of fade) holds under the headline model; H5 (negative 10-year NPV at the median price) holds;
H6 (pricing calendar ageing in the plan pays) holds, but only by 27 PLN a year.

## How it was done

- **Settlement** as in 2026: hourly balancing of import and export, export credited at max(RCE, 0) x 1.23 to a
  deposit usable from the next month for 12 months, refund capped at 30 %, capacity charge by import tier.
- **Controllers** from plain self-consumption to forecast-driven MPC on archived weather forecasts, all causal,
  against a perfect-foresight benchmark; run on three measured inverter archetypes.
- **Ageing** from each run's state-of-charge path with three published LFP models, checked against field data.
- **Pre-registration:** hypotheses, controller revisions and test periods were committed in [PLAN.md](PLAN.md)
  before the data they were tested on were seen. Two outside reviews and a second search of the sources led to
  corrections, registered before full reruns.

## More

- [DETAILS.md](DETAILS.md): what is implemented, every result in short, the review history, all commands
- [paper/draft.md](paper/draft.md): the full write-up with literature
- [PLAN.md](PLAN.md): every design and result in time order
- `results/`: one folder per analysis with `summary.md`; `results/review/`: reviews, corrections, before/after

## Quick start

```bash
pip install -e ".[dev]"
rcebat demo                                    # synthetic fortnight, tests the pipeline
bash analysis/rerun_all.sh                     # every result in order (about 16 h on two cores; HTW zip in data/htw/)
pytest && ruff check .
```

## Data and licence

PSE RCE data are downloaded at run time into `data/` (ignored by git). Open-Meteo weather is CC BY 4.0. The HTW
Berlin load profiles (Tjaden et al. 2015) are downloaded by hand and not redistributed; only per-household summaries
are in `results/`. `rcebattery/_blast` is NREL BLAST-Lite code under BSD-3. Code: MIT.
