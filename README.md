# rce-home-battery

Does a home LFP battery pay for a Polish prosumer in net-billing, who sells at the quarter-hour market price RCE,
once the battery's ageing is priced? And how should it be run and sized?

Status: **reviewed twice and rerun (2026-12-13); backtest stages 1 (C0, C1, C*) and 2 (C2, C3) done, C3 revised as C3b on a separate period and tested once; quantile controller C4 developed and tested once (H1, H2); C5 (calendar ageing priced in the plan) and C1d (delayed charging) tested once (H6), C1d also across capacity, tariffs and cost; NPV with residual value as a sensitivity; G11 and G12 per operator with their zone layouts; capacity sweep 0-20 kWh (H3); spread compression (question 3); G12 and dynamic import tariffs; cost scenarios.** The research design, hypotheses and data sources
were fixed in [PLAN.md](PLAN.md) before any data were downloaded. **All results below come from the pipeline as
corrected after the reviews of 2026-12-11 and 2026-12-12 and a second search of the sources** (PLAN.md, "Corrections
after the review" and "Second corrections"); the earlier numbers are set against them in
[results/review/before_after.md](results/review/before_after.md) and
[results/review/before_after_round2.md](results/review/before_after_round2.md). The first check is done: the ageing model against
home storage in the field ([results/fieldcheck/summary.md](results/fieldcheck/summary.md)).

## What is implemented

| module | content | tested |
|---|---|---|
| `tariffs.py` | net-billing deposit: RCE x 1.23, zero for negative RCE, 12-month FIFO expiry, refund cap; energy vs distribution charges; deposit shadow price; 2026 G11, G12 and dynamic import tariffs | yes |
| `controllers.py` | C0 no battery, C1 greedy self-consumption, C* perfect-foresight LP (HiGHS) rolling by day; export cap of the 2.2x rule; PV and battery serve the house first | yes |
| `plant.py` | the installation the controllers run on: part-load discharge losses (Schmidt-Sauer form) and standby, three device archetypes from the HTW Stromspeicher-Inspektion 2026; executes any controller's setpoints | yes |
| `ageing.py` | three LFP ageing models: Naumann et al. as published (checked against TUM simses) and two NREL BLAST-Lite models (vendored in `_blast/`, BSD-3), each with `lab`, `pack` and field-fitted scalars; cell temperature with self-heating (lumped thermal model); wear cost per kWh and a convex calendar cost of stored energy for the optimiser; a quick rainflow-and-Miner model for tests | yes |
| `mpc.py` | causal controllers: C2 price rule; C3 hourly MPC on archived Open-Meteo forecasts (lead chosen by availability, 30-day bias correction), seven-day load profile, persistence prices before 15:00; options for C3b (export floor, terminal value, nowcast) and C4 (PV and load quantiles from past forecast errors, guard bands, scenario LP sharing the state of charge); C5 options (calendar cost, no charging on RCE <= 0 by rule); C1d, self-consumption with forecast-based delayed charging | yes |
| `evaluate.py` | backtest stage 1: C0, C1 and C* on quarter-hour RCE 2025-10 to 2026-11, steady-state net-billing bill, deposit valued by month, ageing under nine model-scenario combinations, NPV with and without PME2; later stages, weekly block bootstrap; capacity sweep with four valuations of fade (H3) | parts (inputs, deposit, subsidy); full run from the CLI |
| `fieldcheck.py` | C1 on 74 HTW households with PVGIS PV, aged over 10 years, compared with field data | yes (synthetic); full run needs the HTW zip |
| `economics.py` | NPV with replacement at a state-of-health threshold | yes |
| `data.py` | PSE API v2 (`rce-pln`), Open-Meteo archive, PVGIS hourly PV, HTW Berlin load profiles; cached | parsing only, no live calls in tests |

## Field check of the evaluation model, in short

Under plain self-consumption (C1) the 74 households run 234 equivalent full cycles a year (median), as in the
field. The Naumann et al. LFP model as published loses 2.1 points of capacity a year over 8 years, inside the 2-3
points home batteries lose in the field (Figgener et al. 2024); the NREL BLAST-Lite models lose about 1 point and
need a fitted factor of about 3.5. The Naumann model is the headline, the other eight model-and-scenario
combinations are reported beside it. Standby and part-load losses of the inverter take 2-32 % of the battery's
saving, depending on the device, so every result also carries three device archetypes.

## Backtest stage 1, in short

On quarter-hour RCE from December 2025 to November 2026, a 10 kWh battery under plain self-consumption saves about
835 PLN a year on the median household's bill, and perfect foresight about 1 240 (both including the capacity
charge, whose tier falls as grid import falls). Its ageing, mostly calendar ageing under the headline model, costs
about 1 250 PLN a year, and the 10-year NPV is negative in every combination tried, with or without the PME2 subsidy.
Perfect foresight adds about 390 PLN a year over self-consumption after ageing (+260 at PV 1.5). It is a benchmark, not an upper bound: it plans on monthly deposit values and loses value to the
deposit cap. See results/backtest_stage1/summary.md.

## Backtest stage 2, in short

Without foresight, a simple rule that exports from the battery only when the evening price beats the import price
(C2) adds +161 PLN a year over self-consumption at PV 1.0 kWp per MWh. A model-predictive controller on archived
weather forecasts (C3) adds +252, 85 % of what perfect foresight does. With larger PV (1.5 kWp per MWh) C2 adds
nothing (-26) and C3 +119. See
results/backtest_stage2/summary.md.

## C3b, in short

The registered C3 lost money against self-consumption on a separate development period (October 2024 to
September 2025) because it sold stored energy below what the house later paid for it. The fix chosen there by a
pre-registered rule, allowing battery export only when its value beats the import price (plus wear until the
review; the wear is paid either way), was then run once on the test period: +272 PLN a year over self-consumption
at PV 1.0 kWp per MWh (87 % of what perfect foresight adds) and +124 at PV 1.5, better for every household and under
every ageing model. Two corrections pull in opposite directions: the executor no longer holds back energy for
battery exports the plan would only charge later (about +80), and the capacity charge penalises its larger grid
import (about -80). Part of the gain is slower calendar ageing, because the controller charges later. The battery still does not pay for itself under the
headline ageing model. See results/c3b_test/summary.md.

## C4 and hypotheses H1, H2, in short

C4 plans like C3b but on quantile forecasts. On the development period, guard bands (PV at its 25 % quantile, load at
its 75 %) did best among the quantile variants, though not better than the point forecast; scenarios did worst. Run
once on the test period, C4 beats self-consumption after ageing at PV 1.0 (H1 supported: +239 PLN a year, interval
70 to 480); at PV 1.5 the interval includes zero (+86, -69 to 257). It no longer beats the registered C3 (-24).
Against the same controller on point forecasts it loses 36 [39] PLN a year for every household: the bands keep the
battery fuller and it ages faster. Quantile forecasts do
not pay here (H2, as a clean comparison, not supported). See results/c4_test/summary.md.

## C5 and delayed charging (H6), in short

Calendar ageing is about 70 % of the fade, but the plan priced only cycle wear. C5 adds the cost of holding energy,
derived from the ageing model (0.14 PLN per kWh and day below 70 % SoC, 1.12 above 95 %). Tested once, it beats C3b
(H6 supported) but only by 27 PLN a year at PV 1.0 (interval 14 to 42) and 31 at PV 1.5, positive under all seven
ageing combinations: C3b already keeps the battery low. The larger finding is the simple rule beside it. C1d,
self-consumption that charges only once the forecast PV left in the day just fills the battery, beats plain
self-consumption by about 180 PLN a year for every household. It exports the morning PV, when RCE is higher, stores
the midday PV and ages more slowly. At PV 1.5 it gets 58 % of what perfect foresight adds. See
results/c5_test/summary.md.

Across capacities, tariffs and cost (results/c1d/summary.md), delayed charging gains on every tariff and at every
size, and gains more with larger batteries. It moves the price at which a battery pays only a little: from 680 to 740
PLN/kWh at PV 1.0, and down from 910 to 855 at PV 1.5. Most of its gain is slower ageing, which a 10-year NPV without
residual value barely sees. It never beats G12 with grid charging, and no capacity pays at market prices.

Crediting the life left at year 10 (results/residual/summary.md) moves the break-even prices little, by 0-65 PLN/kWh
without PME2: after 10 years there is little life left above the 80 % threshold, and it is discounted. It widens C1d's
lead over C1 and lifts the best 10 kWh option (C3b-g on G12, low cost, PME2) from -766 to -142 PLN, positive for 48 %
of households. Median and high costs still pay for no one.

## Capacity and H3, in short

A sweep from 0 to 20 kWh (C1 on all 74 households, C3b on the test sample) finds no capacity that pays at 1 500-3 000
PLN/kWh installed under self-consumption, with or without PME2; under C3b one of 25 households just pays at 1 500
PLN/kWh at PV 1.5. The median household breaks even at about 680 PLN/kWh under self-consumption and about 1 100
under C3b (PV 1.0, fade valued). H3, that pricing ageing makes the optimal
battery smaller, is not supported. When fade is valued by what the lost capacity would have saved, it lowers the
price at which a battery pays but does not shrink the battery: saving flattens with capacity, so a cheap battery
is worth oversizing. Only the conventional "saving x state of health" valuation makes the optimum smaller. See
results/h3/summary.md.

## Spread compression, in short

If storage halves the intra-day RCE spread, the forecast-driven controller's gain over self-consumption falls from
about 270 to about 70 PLN a year (10 kWh, PV 1.0), roughly in proportion, and what is left comes from slower calendar
ageing rather than the bill. The price at which a battery pays falls from about 1 100 to about 520 PLN/kWh, below
plain self-consumption's. No capacity pays at market prices in any scenario. See results/spread/summary.md.

## Import tariffs, in short

With 2026 rates, a PV household without a battery pays least on G12 (all 25 households; about 225-320 PLN a year
less than G11), because it buys mostly in the evening and at night. The dynamic tariff is the dearest, since its
imports fall in high-price hours and the regulated tariff is set below the market. With a battery, the best option
is G12 with grid charging at the night rate (or, for 40 % of households at PV 1.0, C3b on G12), but it still loses
about 205 PLN a year once ageing is priced (PV 1.0). 10 kWh breaks even at about 620 PLN/kWh, or 820 with PME2. See results/tariffs/summary.md.

## G12 per operator, in short

Each of the five operators with its own 2026 rates, its seller's prices and its G12 zones (results/operators/summary.md).
G12 is the cheapest tariff without a battery in every area for every household, and G12 with night-rate grid
charging is the best battery option everywhere. The operator matters more than the zone layout. In the PGE and
Energa areas, where the G12 day price is highest, 10 kWh loses about 100 PLN a year net of ageing and breaks even near
700 PLN/kWh (940-950 with PME2). In the Tauron, Enea and Stoen areas it loses 300-350 and breaks even at 540-580.
PGE's seasonal afternoon hours change almost nothing. Meter clocks kept on winter time, as the operator tariffs set
them, shift the summer zones by an hour: that raises the bill without a battery by about 70 PLN a year and improves
the battery's net gain by about 70.

## Cost scenarios, in short

With installed cost split into a fixed part (inverter, installation) and a per-kWh part, the fixed part decides. If
a hybrid inverter has to be bought (about 8 000 PLN with installation), 10 kWh does not pay at any battery price
without PME2. A budget battery at about 700 PLN/kWh, added to PV that already has a hybrid inverter, comes close only
with PME2, on G12 with grid charging: median NPV -766 PLN, positive for 20 % of households. PME2 now needs 2 kWh per
kWp, which rules out 10 kWh for a third of the households at PV 1.0. At median and high 2026 prices nothing pays. See
results/costs/summary.md.

The article draft is in paper/draft.md, a Markdown export of the working draft; its two charts appear there as
placeholders. Next: review of the draft, and the further work listed at its end.

## Review of 2026-12-11, in short

An outside review raised 33 questions; answers with evidence are in `results/review/answers.md`. The corrections
were registered in PLAN.md before any rerun and every result was rerun (`analysis/rerun_all.sh`). Real bugs: the LP forbade discharge to the house in quarter-hours where
the deficit exceeds the battery's power (under 15 PLN/yr), C*'s deposit iteration oscillates and kept the worse of
two plans (C* about 47 PLN/yr too low, so it is a benchmark, not an upper bound), and the registered quarter-hour
netting was never implemented (under 20 PLN/yr). Design issues: λ and g_ref came from the scored year, the wear
cost is an average rather than a marginal, the export floor adds wear that cancels, the 2.2x power rule and the
PME2 rule of 2 kWh per kWp were not applied (the latter removes the subsidy at 10 kWh for 26 of 74 households at
PV 1.0). The conclusions hold: no battery pays at market prices; the margins moved by tens of PLN a year, except
C3b, which gained 70 PLN a year less (results/review/before_after.md); the second review traced that to a reserve rule
(below).

## Second review and source search of 2026-12-12, in short

A second review raised 19 points (`results/review/answers_round2.md`); the largest was real: the forecast-driven
controller held back energy for battery exports that the plan would only charge later, so on many nights the
battery did not serve the house. Searching the sources again with both reviews in mind found three settlement rules
modelled wrongly (`results/review/sources_round2.md`): import and export are balanced per clock hour, not per
quarter-hour; a month's deposit can be used only from the next month; and the capacity charge, left out as a fixed
fee, has tiers set by the year's grid import, so a battery can lower it by about 100 PLN a year. All were registered
in PLAN.md and every result was rerun (`results/review/before_after_round2.md`; each settlement rule on its own in
`results/review/settlement_effect.md`). Self-consumption gains about 80 PLN a year, C3b's gain over it is unchanged
(+272) and now 87 % of what perfect foresight adds, break-even prices rise by about 80 PLN/kWh, and the conclusion
stands: at market prices no battery pays, except at the edge (one household under C3b at 1 500 PLN/kWh).

## Usage

```bash
pip install -e ".[dev]"
rcebat demo            # synthetic fortnight; tests the pipeline, not the hypotheses
rcebat fieldcheck --htw-zip path/to/csv_1min.zip   # about 10 minutes on two cores
rcebat backtest --htw-zip path/to/csv_1min.zip     # stage 1, about an hour on two cores
rcebat backtest2 --htw-zip path/to/csv_1min.zip    # stage 2 (needs stage 1 results), about an hour; pip install .[fast]
PYTHONPATH=. python analysis/c3_dev.py              # C3 revision on the development period (2024-10 to 2025-09)
rcebat dev-inputs --htw-zip path/to/csv_1min.zip   # households on the development year (causal deposit values)
rcebat c3b --htw-zip path/to/csv_1min.zip --options '{"export_floor": "import"}'   # C3b, scored once on the test sample
PYTHONPATH=. python analysis/c4_dev.py 2           # C4 variants on the development period
rcebat c4 --htw-zip path/to/csv_1min.zip --options '{"export_floor": "import", "pv_quantile": 0.25, "load_quantile": 0.75}'   # C4, H1 and H2, about 50 minutes
PYTHONPATH=. python analysis/c5_dev.py 2           # C5 variants and C1d on the development period, about 30 minutes
rcebat c5 --htw-zip path/to/csv_1min.zip --options '{"calendar_scale": 1.0}'   # C5 and C1d, H6, about an hour
rcebat c1d --htw-zip path/to/csv_1min.zip  # C1d across capacity, tariffs and cost, about 70 minutes (resumes from the caches)
rcebat residual                             # NPV with residual value over the cached runs (seconds)
rcebat operators --htw-zip path/to/csv_1min.zip   # G11 and G12 per operator and zone-layout tests, about 3 h 15 min
rcebat h3 --htw-zip path/to/csv_1min.zip   # capacity sweep and H3, about 3 h on two cores (resumes from data/cache_h3)
rcebat spread --htw-zip path/to/csv_1min.zip   # question 3: spread scaled to 75 and 50 %, about 3 h (resumes from data/cache_spread)
rcebat tariffs --htw-zip path/to/csv_1min.zip  # G12 and dynamic import tariffs, about 1.5 h (resumes from data/cache_tariffs)
PYTHONPATH=. python analysis/cost_rerun.py 2           # low-wear reruns for the cost scenarios, about 40 minutes
rcebat costs                                    # cost scenarios over the cached runs (no simulation)
bash analysis/rerun_all.sh [step]                # every result in order (about 20 h on two cores; sweeps resume)
pytest
ruff check .
```

## Data

PSE publishes no licence for its API data, so the repository does not contain them: they are downloaded at run time
into `data/` (ignored by git). Open-Meteo data (weather for PV) are CC BY 4.0. The HTW Berlin load profiles (Tjaden et al. 2015) are
downloaded by hand from the HTW share named in `rcebattery/data.py` and are not redistributed; only per-household
summary statistics are in `results/`. PVGIS output is fetched and cached. `rcebattery/_blast` is NREL BLAST-Lite code
under BSD-3 (its LICENSE and NOTICE are kept). See PLAN.md for every source.

## Licence

MIT
