# Home battery under RCE: research plan

Written on 2026-12-09, before any data was downloaded or any model was fitted. Hypotheses, event definitions,
controllers and the evaluation period are fixed here. Anything added after the first run will be listed at the end
under "Added after the first run (not pre-registered)".

## Question

A Polish prosumer in net-billing sells surplus energy at the quarter-hour market price RCE and buys at a retail
tariff. Midday RCE is often near zero or negative, evening RCE often above 1 PLN/kWh. Does a home LFP battery pay,
and how should it be run, once its ageing is priced?

1. How much of the perfect-foresight value of a home battery does a realistic, forecast-driven controller recover,
   net of cycle and calendar ageing?
2. Which capacity maximises NPV under the 2.2x power rule and the export cap, with and without the PME2 subsidy?
3. How sensitive is the answer to the compression of price spreads as storage spreads?

## What is already known

Polish studies (all case studies or NPV with simple dispatch; none prices ageing from the SoC path):
- Cieslak (2024), Energies 17(15) 3618: storage raises self-consumption from 28.6% to 60.4%.
- Wisniewski and Pawlak (2025), Energies 18(24) 6615: PV-BESS without subsidy, 10-year horizon.
- Lach and Jasinska-Biliczak, Annales UMCS sectio H 60(2) 61-74: Krakow case study, NPV/IRR.
- Siewierski, Wedzik and Szypowski, SSRN 5384805: hourly LP sizing of PV, electricity and heat storage.
- Kazanecka et al. (2026), Energies 19(5) 1383: HEMS under a dynamic tariff, selected days of Aug and Oct 2025,
  DAM price forecasts, 10 kWh battery. Ageing is out of scope; the authors name battery life-cycle cost as the next
  step. This is the closest prior work and the gap this project fills.
- Goryl (2025), Energies 18(15) 4090: measured 10 kWh battery with a heat pump, variable tariffs.
- Michalski, Polanski and Nems (2024), Sustainability 16(13) 5635: 5 kWp, hourly net-billing at 2023 prices;
  storage lifts sales profit by 35% (211 EUR/yr), but payback exceeds the 10-15-year warranty unless the battery is
  cheap and subsidised. No ageing or replacement in the cash flows.
- Neugebauer, d'Obyrn and Solowiej (2024), Energies 17(13) 3075: northeast Poland, 30 years; under net-billing
  storage is optimal only with fast price growth.

Sizing, tariffs and market (added 2026-12-10):
- Jakus, Novakovic, Vasilj and Jolevski (2025), Energies 18(9) 2391: Croatia, MILP sizing with replacement cost;
  under 15-minute net billing the optimum is about 3-7 kWh at 200 EUR/kWh, and storage fails at 450 EUR/kWh with
  high sellback.
- Lorenz et al. (2026), Energy Policy 209, 114952: 448 German households; a dynamic tariff adds 12.7% to a 10 kWh
  battery's net gain.
- Mirletz and Laws (2023), NREL/CP-7A40-86194: perfect forecasts overstate value by 1-8%.
- Savelli (2026), Zenodo 19355160 (doi 10.1177/01956574261467508): +10% storage capacity cuts storage profit by 8%
  in Europe; context for the spread-compression scenarios.
- Angenendt, Zurmuhlen, Axelsen and Sauer (2018), Applied Energy 229, 884-899: forecast-based operation for battery
  lifetime and less curtailment; the natural next controller (delayed charging).

Ageing models and ageing-aware operation:
- Xu, Zhao, Zheng, Litvinov and Kirschen (2018), IEEE Trans. Power Systems (arXiv 1707.04567): piecewise-linear
  cycle-depth cost for market bids.
- Shi, Xu et al. (arXiv 1703.07968, 1709.05715): the rainflow cycle cost is convex.
- Naumann et al. (2018), J. Energy Storage 17, 153-169 (calendar) and (2020), J. Power Sources 451, 227666 (cycle):
  semi-empirical LFP/graphite model; data on Mendeley (10.17632/kxh42bfgtj.1, 10.17632/6hgyr25h8d.1).
- Collath et al. (2022), J. Energy Storage 55, 105634 (review); Collath et al. (2023), Applied Energy 348, 121531.
- Figgener et al. (2024), Nature Energy 9, 1438-1447: 21 German home storage systems, up to 8 years, about 2-3
  points of usable capacity lost per year; data on Zenodo (record 12091223).
- Karim, SSRN 7548374: throughput vs rainflow disagreement is mostly accounting convention; forecast-driven control
  with ageing penalty beats greedy self-consumption.
- Zimmer et al., SSRN 5393737: a single constant ageing penalty does not fit the whole life.
- Mendoza Santa Cruz et al., SSRN 7428960: resting SoC can outweigh C-rate in LFP ageing under grid duty.

Forecasts and decisions:
- Lago, Marcjasz, De Schutter and Weron (2021), Applied Energy 293, 116983: EPF best practices, epftoolbox.
- Nitka and Weron (2023), Operations Research and Decisions 33(3) 105-118, citing Uniejewski and Weron: quantile
  bidding on the Polish DAM earned 5-19% more than point-forecast bidding.
- Andrei, ..., Petukhina, SSRN 6872381: probabilistic forecasts beat a fixed schedule for battery arbitrage in RO,
  BG, HU, CZ (no Poland).
- Matsumoto and Sasanuma, SSRN 6598009: optimizer's curse; guard bands from forecast-error quantiles.
- Elliot, SSRN 7615054: forecast-driven dispatch captures 41-49% of perfect foresight in the Australian NEM.
- Li, SSRN 6859240: perfect-foresight arbitrage revenue in ERCOT fell from 213 to 61 USD/kW-yr, 2023-2025.
- Kaps and Netessine, SSRN 4219247: non-market valuation of home storage (0.29 EUR/kWh median, Germany).

## Rules modelled (state of 2026-12-09)

- Export: valued at RCE x 1.23 into the prosumer deposit. A negative RCE leaves the deposit unchanged (export earns
  zero). Each deposit amount is usable for 12 months; the unused remainder is refunded up to 30% of the value of the
  energy exported in that month (RCE option).
- The deposit pays for energy only. Distribution charges, the capacity charge and fixed fees are paid in full.
- RCE resolution: 15 minutes from 2025-10-01, hourly from 2024-07-01. How the operator nets import and export
  within the settlement period is not stated unambiguously in the sources found. Main run: netting per quarter-hour.
  Sensitivity: netting per hour with the hourly mean of quarter-hour RCE.
  (2026-12-12: the sources found since state hourly balancing; see "Second corrections, design".)
- Import tariffs: (a) fixed seller price, G11 distribution; (b) dynamic seller price (DAM-based), G12 or G12e
  distribution. 2026 distribution rates of the operator in question, VAT included.
- Hardware rule from 2026-12-01: battery power up to 2.2x the PV power without summing, provided PV plus battery
  export no more than the PV power. The export cap is a hard constraint in every controller.
- Charging from the grid to export later: excluded in the main run, because its legality is disputed; reported as
  a sensitivity.
- Subsidy scenario PME2: up to 19,000 PLN per metering point, at most 30% of eligible cost, battery of 10 kWh or more.

## Information timing

RCE is derived from the day-ahead market and published in the early afternoon for the next day; the backtest treats
next-day prices as known from 15:00 (conservative; changed from 14:00 in the review of 2026-12-09). At the evening
decision point, prices for the next day are therefore known. Price uncertainty enters through:
- the value of energy held over midnight into the day after (D+2 prices, not yet known);
- decisions taken before 15:00.
The larger uncertainty is in PV output and household load, which are forecast in every controller except C*.

## Data

| source | content | access | licence and handling |
|---|---|---|---|
| PSE API v2, api.raporty.pse.pl | rce-pln (RCE, from 2024-06-14 in the API), his-wlk-cal (PV, wind, demand) | free, no key | no licence found: downloaded at run time, not redistributed, vintage recorded |
| ENTSO-E Transparency (entsoe-py) | PL day-ahead prices, load and RES forecasts | free token | download at run time |
| Open-Meteo | historical weather, archived forecast runs (no look-ahead) | free, non-commercial | CC BY 4.0 |
| PVGIS (JRC) | hourly PV output by location (SARAH3: instantaneous values at minute 10 of each UTC hour) | free | reuse with attribution |
| HTW Berlin load profiles | 74 single-family households, 2010; the 1-minute version is used | free (password-protected share) | readme states "CC-BY-NV-4.0": cite Tjaden et al., not redistributed |
| WPuQ (Schlemminger et al. 2022, Sci. Data 9, 56) | 38 houses, 10 s, with heat pumps | open | cite |
| Own CSIRE / Moje IRE export | 15-min import and export of one Polish household | private | validation only, not published |
| OSD standard profiles (IRiESD) | G11, G12 profiles | public | baseline |
| Naumann LFP data, BLAST-Lite | LFP calendar and cycle ageing | data CC BY 4.0 on Mendeley, but file downloads sit behind a bot challenge; BLAST-Lite BSD-3 | NREL's model identified on these data is vendored (see notes) |
| Figgener field data | 21 home storage systems, 2015-2022, 1 s (146 GB) | open (Zenodo), CC BY 4.0 | published fade rate used as the calibration target |
| sun.store / battery.index, retail quotes | battery cost per kWh | public | cost scenarios |

TGE data are licensed and are not used. Static files are pinned by SHA-256.

## Controllers

| id | controller | information |
|---|---|---|
| C0 | no battery | none |
| C1 | greedy self-consumption: charge from PV surplus, discharge to load | none |
| C2 | rule: as C1, but discharge to the grid in the evening when RCE x 1.23 exceeds a threshold | known prices for D |
| C3 | MPC, rolling 15-min, point forecasts of PV and load, known D prices, point D+1 | causal |
| C4 | as C3 with quantile forecasts (scenarios or guard bands) | causal |
| C* | perfect-foresight LP | ex post, upper bound |

Ageing enters the objective of C3, C4 and C* as a wear cost per kWh discharged, derived from the evaluation model's
cycle fade per equivalent full cycle (`ageing.wear_cost_per_kwh`, values in results/fieldcheck/summary.md) for the
same model and scenario that scores the run. A cycle-depth cost (piecewise linear, Xu et al.) and a penalty on time
at high SoC are later refinements. Variants without the ageing term are run to measure its effect.

## Ageing evaluation

All controllers are scored on the same ex-post ageing model, independent of the cost used inside the optimiser.
Revised twice on 2026-12-09, after the field checks below and before any backtest (the first revision made
`lfp_250ah` with a field scalar of 3.65 the headline; it is now a sensitivity):
- **models** (`ageing.AGEING_MODELS`): `naumann_lfp`, the Naumann et al. calendar (2018) and cycle (2020) models with
  their published coefficients, implemented here and checked against TUM simses 2.1.1 (calendar identical to machine
  precision, cycle within 0.02 % over two years); and the NREL BLAST-Lite models `lfp_250ah` (large-format LFP) and
  `lfp_sony_murata` (NREL's own identification on the Naumann data), vendored in `rcebattery/_blast`;
- **temperature:** room temperature 20 C (10-30 C reported) plus self-heating of the cells from a lumped thermal
  model (`ageing.cell_temperature`; parameters estimated, to be fitted to the Figgener data);
- **plant:** every controller runs on, or is executed on, the `median` device of `rcebattery.plant` (part-load
  discharge losses, 15 W standby); the `best` and `worst` devices are reported beside it;
- **scalars:** `lab` (1.0), `pack` (1.33, BLAST-Lite's rule of thumb that packs live 20-30 % shorter than cells) and
  `field` (fitted so that C1 loses 2.5 points a year over 8 years: 1.21 for `naumann_lfp`, 3.63 and 3.45 for the
  BLAST models);
- **headline:** `naumann_lfp` with `lab`. Reason: it is the model the plan named from the start, and as published it
  already lands inside the field range (2.09 points a year under C1, against 2-3 measured) without a fitted scalar,
  whereas the BLAST models need a factor of 3.5-3.6 fitted to a mixed-chemistry, first-generation field average.
  The other eight combinations are reported beside every headline number, and a conclusion whose sign changes
  across them is reported as model-dependent, not as a finding;
- replacement at 80% (sensitivity 70%) state of health.
The quick rainflow-and-Miner model in `ageing.py` keeps illustrative parameters and is used only in tests and the
synthetic demo.

## Hypotheses

- **H1 (value of control).** C4 earns more net value than C1 after ex-post ageing. Test: annual net value
  difference, 95% interval from a weekly block bootstrap, across the HTW households.
- **H2 (forecast type).** C4 beats C3 net of ageing (quantile over point, transferring the Polish DAM result of
  Uniejewski and Weron to a prosumer).
- **H3 (pricing ageing changes the decision).** The NPV-optimal capacity with ageing priced is smaller than without.
- **H4 (calendar ageing matters).** For C1 with LFP, calendar fade is at least 30% of total fade over 10 years.
- **H5 (economics).** Without subsidy, a 10 kWh battery at the median 2026 price has negative 10-year NPV for the
  median household under C1, and the sign under C4 is reported whatever it is.
- **H6 (pricing calendar ageing in the plan pays; added 2026-12-10, 17:07, before any C5 run).** C5, C3b with the
  calendar cost of stored energy in its LP, earns more net value than C3b. See "C5: priced calendar ageing and
  delayed charging, design".
- **Reported without a threshold:** the share of C* value recovered by C3 and C4; equivalent full cycles per year;
  fade per year; NPV across capacity 0-20 kWh.

Prior expectation: the Polish profitability studies and Figgener et al. suggest thin margins and slow fade (about 200
equivalent full cycles a year under C1). A null result for H1 or H2 is reported as a result.

## Evaluation

- Main period: 2025-10-01 to 2026-11-30 (quarter-hour RCE). Secondary: 2024-07-01 to 2025-09-30 (hourly RCE).
- Walk-forward: forecast models are fitted only on data before the decision time; weather inputs come from archived
  forecast runs, not reanalysis.
- Metrics: annual bill, deposit balance and refunds, capture ratio vs C*, equivalent full cycles, fade, NPV over 10 and
  15 years.
- Scenarios: battery capex (low, median, high from the price index), discount rate, spread compression (RCE
  evening-minus-midday spread scaled down by 25% and 50%), PME2 subsidy.

## Checks

- Energy balance closes at every step; SoC stays within limits; the export cap is never exceeded.
- Constant prices give zero arbitrage value; zero PV gives no export.
- Rainflow output matches the reference package on random and recorded SoC paths.
- C1 on a German profile reproduces the order of magnitude of Figgener et al.: about 200 equivalent full cycles and
  2-3 points of fade per year. If it does not, the ageing model is recalibrated before any hypothesis is tested.
  Done 2026-12-09 (`rcebat fieldcheck`, results/fieldcheck/summary.md): cycles pass (median 234 a year, range
  158-256, over 74 households, `median` device); fade passes for `naumann_lfp` as published (2.09 points a year over
  8 years) and fails for the BLAST models as identified (about 1 point), which therefore carry the `field` scalar.
  See "Field check of the ageing model" below.

## Repository layout

```
rcebattery/
    data.py         PSE, ENTSO-E, Open-Meteo, PVGIS, load profiles; download at run time, SHA-256 pins
    tariffs.py      net-billing deposit (x1.23, 12 months, refund cap), distribution and seller tariffs
    forecasts.py    PV and load forecasts, point and quantile; D+1 price forecast
    controllers.py  C0-C4 and C* (LP via HiGHS)
    plant.py        installation model: part-load losses, standby; executes any controller's setpoints
    ageing.py       BLAST-Lite LFP models with scalar scenarios, wear cost for the optimiser; quick rainflow model
    _blast/         vendored NREL BLAST-Lite code (BSD-3)
    fieldcheck.py   C1 on HTW households with PVGIS PV, ageing against field benchmarks
    economics.py    NPV, replacement, subsidy, capex scenarios
    evaluate.py     walk-forward runs, block bootstrap
    report.py, cli.py
tests/
results/fieldcheck/summary.md
results/summary.md
```

## Related open-source code

Reference only unless the licence allows reuse in an MIT project.

- EMHASS (MIT): LP home energy optimiser; battery wear only as a flat cost per kWh.
- Akkudoktor EOS (Apache-2.0): home energy optimisation with dynamic prices.
- BASOPRA (GPL-3.0): residential battery schedule optimiser (research code).
- ha-rce-pse (AGPL-3.0) and PolishEnergyPrices (MIT): RCE and Polish tariffs in Home Assistant.
- epftoolbox (Apache-2.0): EPF benchmark and LEAR/DNN models.
- rainflow (MIT), fatpack (ISC), BLAST-Lite (BSD-3), pvlib (BSD-3), entsoe-py (MIT).
- Commercial Polish price forecasts exist (pradcast.pl, rdn.jest.pro); not used.

## Modelling notes added while building the scaffold (2026-12-09, before any data)

- **Deposit shadow price.** The deposit pays for energy only, and what is unused after 12 months is refunded at
  most in part. A PLN of deposit is therefore worth between the refund share and one PLN, depending on whether the
  household's yearly energy purchases absorb its credits. The optimisers value exports at
  lambda x max(RCE, 0) x 1.23, with lambda set by iterating the settlement to a fixed point. On a synthetic
  summer fortnight with an oversized PV array, lambda fell to the refund share (0.30): linear valuation at
  lambda = 1 would have overstated the value of evening exports. Whether lambda is near 1 or near the refund share
  for a real household is an empirical question of the backtest, reported per household.
- **Refund base.** The refund cap is applied to the export value without the 1.23 factor; flagged below.
- **House first in the LP (bug fixed 2026-12-09, before any backtest).** The first LP let PV go to the grid while
  the house bought from it whenever the export value exceeded the import price, which the meter's physics forbids.
  `pv_load` is now fixed at min(PV, load), and battery export is bounded by the time-sharing hull
  d * dis_exp <= (P - d) * dis_load (the battery may alternate between full discharge and rest within a step, but
  always serves the house first). Found by the test that runs an LP plan through the plant model.

## Field check of the ageing model (2026-12-09, before any backtest)

**Second run (same day): three models, real device, self-heating.** `naumann_lfp` added, C1 run on the `median`
device, cell temperature with self-heating. Medians over the 74 households, 10 years at 20 C room temperature:
- cycles 234 a year (158-256); mean SoC 0.42; mean self-heating 1.45 K (1.01-1.80);
- `naumann_lfp` as published: 2.09 points a year over 8 years (2.01-2.15), 5.9 in the first year (square-root law),
  calendar share 0.68; field scalar 1.21 (0.97-1.45 for 2-3 points a year);
- BLAST models as identified: 0.99 (`lfp_250ah`) and 1.18 (`lfp_sony_murata`) points a year over 8 years; field
  scalars 3.63 and 3.45;
- self-heating raises 10-year fade by 3 % (`naumann_lfp`), 6 % (`lfp_sony_murata`) and 0 % (`lfp_250ah`); a room
  10 C colder or warmer moves `naumann_lfp` by -15 % / +18 %;
- devices: the battery cuts grid import by 1487 kWh a year on constant efficiencies, 1465 on the `best`, 1393 on
  the `median` and 1154 on the `worst` device (standby 16, 62 and 271 kWh a year);
- wear cost for the optimiser, `naumann_lfp` `lab`: 0.134 PLN per kWh delivered per 1000 PLN/kWh of replacement cost
  (0.06-0.46 across all nine combinations).
- **Caveat on shape:** the Naumann laws are square-root in time and cycles, so fade is front-loaded (5.9 points in
  year 1, 1.9 a year on average over 10), while Figgener et al. report near-linear field trends. Compare the shape,
  not only the mean, once per-system field data are used (review item 2).

The first run's bullets below are kept as run; their scalars were superseded by the second run.

Setup: C1 on the 74 HTW Berlin households (2010 load) with PVGIS PV for Warsaw (2010 weather), PV kWp = 1.5 x
annual MWh, battery kWh = kWp, 0.5 C, SoC 5-100%, 10 years at 20 C. Results in results/fieldcheck/.

- **Cycles:** median 229 equivalent full cycles a year (155-251), mean SoC 0.43, self-sufficiency 0.67. In line with
  the field order of magnitude.
- **Fade as identified in the lab is too slow.** Mean over 8 years: 0.98 points a year (`lfp_250ah`) and 1.13
  (`lfp_sony_murata`); with the pack rule of thumb 1.20 and 1.33. Field: 2-3. The models are scaled up by 3.65 and
  3.74 in the `field` scenario.
- **The field target is probably high for current LFP.** Figgener et al. measured first-generation systems, and their
  method was validated on NMC, LMO and LFP; the published average does not single out LFP. Hence `lab` and `pack`
  stay in every table.
- **The two models disagree on what ages the battery.** Calendar share of 10-year fade under C1: 0.19-0.25
  (`lfp_250ah`) against 0.56-0.77 (`lfp_sony_murata`). So the cycle wear cost differs by a factor of about 2-3:
  0.16 vs 0.06 PLN per kWh delivered at `lab` and 0.48 vs 0.26 at `field`, per 1000 PLN/kWh of replacement cost.
  That is of the order of tenths of a PLN per kWh, where the evening-minus-midday RCE spread also lies (to be
  measured in the backtest), so the choice of ageing model can decide whether dispatching for price pays. It is the
  reason all six combinations are carried to the backtest.
- **H4 is model-dependent before it is tested.** Under C1 with HTW loads, calendar fade is above 30% of total with
  `lfp_sony_murata` and below with `lfp_250ah`. H4 stays as registered and is reported per model.
- **Temperature:** fade rises with temperature for `lfp_sony_murata` (0.71 to 1.41 points a year, 10 to 30 C, lab)
  but not for `lfp_250ah`, whose cycling loss is highest in the cold (1.01 at 10 C, 0.91 at 20 C).
- **Deviation from the plan:** the plan said the ageing parameters would be fitted to the Naumann et al. data. The
  Mendeley file downloads are behind a bot challenge that was not circumvented, so NREL's published identification
  on the same data (Gasper et al. 2022) is used instead of an own fit.
- **PV timing:** PVGIS-SARAH values are instantaneous at minute 10 of each UTC hour (summer output at 06:10 and
  15:10 UTC is equal, symmetric about solar noon near 10:40 UTC in Warsaw). `data.to_steps` interpolates them to the
  quarter-hour midpoints. Holding each value over its hour, as a first exploratory run did, shifts PV about 20
  minutes late.

## Backtest stage 1 (design fixed 2026-12-09, before the first full run)

`rcebat backtest`, module `rcebattery.evaluate`; results in results/backtest_stage1/.
- **Period:** 2025-10-01 to 2026-11-30; the 12 months 2025-12-01 to 2026-11-30 are scored, the first two months
  warm up the battery and the deposit.
- **Prices:** quarter-hour RCE from the PSE API (40 900 quarter-hours, complete). PSE labels the repeated autumn
  hour "02a" and skips the spring hour, so rows are placed by their order within each business day.
- **Loads:** the 74 HTW profiles placed on the period by weekday and nearest day of year, at the same local clock
  time (daylight saving handled; public holidays not matched).
- **PV:** Open-Meteo archive plane-of-array irradiance for Warsaw (35 deg, south) and air temperature, NOCT model,
  scaled by 0.981 so that the same model reproduces PVGIS on 2010 (hourly correlation 0.92;
  `analysis/pv_check.py`). The report window yields 1 200 kWh/kWp.
- **Sizing:** PV 1.0 and 1.5 kWp per MWh of annual load, both reported (1.0 is close to a balanced annual export
  and import at this yield; 1.5 matches the field check and older, larger installations); battery 10 kWh / 5 kW.
- **Tariff:** G11 2026, energy 0.62 and variable distribution 0.40 PLN/kWh gross; fixed charges omitted.
- **Controllers:** C0; C1 on each device; C* planned on constant efficiencies and executed on each device, with no
  ageing cost, the headline model's cycle wear cost (0.19 PLN/kWh) and the highest one (0.64 PLN/kWh).
- **Deposit, two changes found while building stage 1:** (1) costs are scored in steady state, the window's flows
  and prices repeated three years and the third year's cash counted, because a 12-month window leaves a large open
  deposit balance whose value is arbitrary; (2) C* values exports by calendar month at the marginal value of that
  month's deposit lot: 1 PLN per PLN if the lot is used or refunded in full, 0.24 if its rest exceeds the refund cap
  (30 % of the month's export value without the 1.23 factor), because the extra credit is then lost except for the
  rise in the cap. The earlier single average lambda overvalued summer exports of households with large PV.
- **Ageing cost** per year = replacement cost (70 % of 2 000 PLN/kWh) x mean yearly fade over 10 years / 20 %.
- **Testable in stage 1:** H4 (calendar share under C1) and H5 (NPV under C1). C* bounds what any controller can add
  over C1, so a small C* - C1 gap after ageing would already say that H1 cannot hold by much. H1, H2 need C3/C4; H3
  needs the capacity sweep.
- **Central battery price** 2 000 PLN/kWh installed is a working assumption until the price index is chosen; NPV is
  shown at 1 500-3 000 PLN/kWh with and without PME2.

## Backtest stage 2: causal controllers (design fixed 2026-12-09, 16:36, before the run's results)

`rcebat backtest2`, controllers in `rcebattery.mpc`; same inputs and scoring as stage 1; results in
results/backtest_stage2/.
- **C2:** C1 on the device, plus battery export between 16:00 and 22:00 local whenever lambda_m x 1.23 x max(RCE, 0)
  reaches the import price plus the headline wear cost (1.02 + 0.19 = 1.21 PLN/kWh): only then does an exported kWh
  beat serving the house later. lambda_m from C1's ledger. All 74 households, every device.
- **C3, deviations from the registered design, for compute:** re-planned every hour instead of every 15 minutes
  (about 10 000 LP solves per household-year and pass), and run on a stratified sample of 25 households (every third
  by annual load) on the median device. C1 and C* come from stage 1 for the same households.
- **C3 forecasts:** archived Open-Meteo forecasts (Previous Runs API, best-match model) of plane-of-array irradiance
  and temperature at leads of 1, 2 and 3 days. For each hour of the horizon the shortest lead whose run was out by
  the decision time (valid time - lead + 6 h <= now) is used, scaled by the observed-to-forecast PV ratio of the
  previous 30 days. Checked before use: over the period the 1-day lead under-forecasts irradiance by 19 % (hourly
  correlation 0.91), the 2- and 3-day leads are unbiased (0.94, 0.92); the bias correction is causal and handles this
  without choosing a lead ex post. Load: mean of the previous seven days per local quarter-hour. Prices: known for
  the current day, for the next day from 15:00, persistence before.
- **C3 execution in modes:** charge from actual surplus when the plan charges, when behind the planned SoC, or when
  RCE <= 0; cover the actual house deficit unless the plan holds energy on purpose, keeping a reserve for exports
  planned later; export from the battery where the plan does.
- **Deposit learning:** `C3_naive` plans with the monthly deposit values of C1's ledger, `C3` with those of
  `C3_naive`'s own ledger (a year of its own bills), as C* iterates on its own ledger.
- **Reported:** C2 - C1 and C3 - C1 net of ageing with a 95 % interval of the median from resampling households
  (the registered weekly block bootstrap is kept for H1 on C4); share of C*'s gain recovered by C3 (registered,
  no threshold). H1 and H2 need C4 and stay open.
- **Solver:** the LP is unchanged; `highspy` calls HiGHS directly when installed (same optimum, tested).

## C3 revision: development protocol (fixed 2026-12-09, 17:55, before any development run)

The stage 2 period stays the test period. C3b is developed on other data and scored on the test period once.
- **Development data:** 2024-08-01 to 2025-09-30, scored 2024-10-01 to 2025-09-30 (RCE hourly then, published by
  PSE as four equal quarter-hours); weather, archived forecasts and load mapping as in stage 2; PV 1.0 kWp per MWh;
  median device; headline ageing. Households: the 49 outside the stage 2 test sample, sorted by annual load, every
  fifth from the first (10 households).
- **Variants** (all plan with C1's monthly deposit values, one pass): V0 = C3 as registered; V1a, V1b = terminal
  value of 0.40 and 0.79 PLN per kWh left in the battery at the end of the horizon (0.79 = (import price - wear)
  x discharge efficiency, the value if the kWh later serves the house; 0.40 half that); V2 = battery export only
  where its value reaches the import price plus wear (1.21 PLN/kWh, C2's threshold); V3 = nowcast from the last two
  hours of measured PV; V4a = V1a + V2 + V3; V4b = V1b + V2 + V3. Deposit learning on V4a: C1's ledger (one pass),
  own ledger (two passes), damped (mean of the two).
- **Selection:** the variant with the highest median net-value gain over C1 on the development households; among
  variants within 10 PLN/yr of the best, the one with the fewest options. The same rule picks the deposit learning
  (C1's ledger counts as fewest). If nothing beats V0 by more than 10 PLN/yr, C3b = V0.
- **Test:** C3b on the stage 2 test sample (25 households), both PV sizings, scored exactly as stage 2.

## Second corrections: result (2026-12-13, 01:00)

All results rerun once with the corrected pipeline (`analysis/rerun_all.sh`, 2026-12-12 08:45 to 2026-12-13 00:49,
code d44f523, caches moved aside first). A first start at 07:02 without design item 9 was stopped at 08:40 during H3
(see item 9). Before and after: `results/review/before_after_round2.md`; each settlement correction on its own:
`results/review/settlement_effect.md`. Medians, PLN/yr, 10 kWh, headline ageing; PV 1.0 [1.5].

- **Self-consumption looks better, the gap to foresight barely moves:** C1 net -430 [-470] (was -513 [-606]), mostly
  the capacity charge: a battery moves many households down a tier (about 100 PLN/yr). C* - C1 +388 [+260] (was +403
  [+263]); C* forfeits 564 [1,450] PLN of deposit (was 691 [1,485]) now that its passes are chosen with ageing.
- **C3b recovers more of foresight's gain, for a different reason:** +272 [+124] over C1 (was +274 [+156]), 87 %
  [70 %] of C*'s gain (was 72 % [55 %]). The reserve fix adds about 80 PLN/yr; the capacity charge takes about as much
  back, because C3b imports 1,875 kWh a year against C1's 1,187. The round-1 explanation (deposit values from C1's
  ledger) is withdrawn: the shortfall was the reserve rule. C3 - C1 +252 [+119] (was +195 [+30]).
- **Settlement corrections alone** (five households, `settlement_effect.md`): hourly balancing costs the battery 8-29
  PLN/yr (netting inside the hour is free without it); the next-month deposit moves C3b by +44 and C* by -13; the
  capacity charge adds about 100 to C1, 0 to C3b, 15 to C*.
- **Hypotheses:** H1 supported at PV 1.0 (C4 - C1 +239, 95 % interval 70 to 480), not at PV 1.5 (+86, -69 to 257),
  as before. H2 not supported (C4 - C3b -36 [-39]); C4 no longer beats the registered C3 (-24 [-32]). H3 not supported
  at either sizing (it was reversed at PV 1.0). H4 unchanged (0.73). H5 holds (C1 at 2,000 PLN/kWh: -14,019
  [-13,797]; cost model -15,988 [-15,496]). H6 supported: C5 - C3b +27 [+31], intervals 14 to 42 [18 to 42].
- **Capacity:** break-even with fade valued 680 [910] PLN/kWh under C1 (was 600 [760]) and 1,100 [1,140] under C3b (was
  1,020 [950]); with PME2 810 [910] under C1. Under C3b one of 25 households has a capacity that pays at 1,500 PLN/kWh
  at PV 1.5 (fade valued); none under C1.
- **Tariffs and operators:** G12 is still cheapest without a battery for every household. With a battery the best
  option at PV 1.0 is G12 with grid charging (C3b-g) for 60 % of households and C3b on G12 for 40 %; its median net
  gain -204 [-363] (was -205 [-459]). Per operator, C3b-g on G12: PGE -96, Energa -111, Tauron -301, Enea -312, Stoen
  -352 (was -69 to -358).
- **Cost:** with F = 2,000 the best option breaks even at 425 PLN/kWh, 623 with PME2 (was 456 and 627); at the low
  cost with PME2 its median NPV is -766 PLN, positive for 20 % of households (was -638, 32 %); with residual value
  -142, positive for 48 %.
- **Spread:** at half the spread C3b - C1 falls to +68 at PV 1.0 (was +95); at PV 1.5 it rises to +213, above C*'s +191.

## Second corrections, design (fixed 2026-12-12, 06:55, before any rerun)

Decision of 2026-12-12, 06:45: correct the second review's points, search the sources again with both reviews in
mind, and rerun every result. The source search found two settlement rules modelled wrongly (section "Rules
modelled" above); they are corrected together with the review's points, and each result is scored once with the new
code. The round-1 results stay in git (commit 5862884) and are set against the new ones in
`results/review/before_after.md`. The hypotheses keep their registered wording. Sources:
`results/review/sources_round2.md`.

Settlement (source search):
1. **Hourly balancing.** The seller balances import and export over each clock hour, on all phases ("sumaryczne
   bilansowanie"; Eb(t) per hour in the net-billing annexes of Enea and PGE Energetyka Kolejowa; Tauron and PGE
   customer pages), and the 15-minute RCE of 2025-10-01 did not change that. The hour's net export is split equally
   over its four quarter-hours and each part valued at that quarter's max(RCE, 0), as the ministry answered
   (Globenergia): net export x the hour's mean of max(RCE, 0). Net import is priced the same way (constant within the
   hour on G11 and G12; the hourly mean on the dynamic tariff, as modelled). Was: netting per quarter-hour, the main
   run registered when the sources were unclear. `NetBillingRules.netting = "hour"`; "step" reproduces round 1.
2. **Deposit from the next month.** A month's deposit is assigned to the account in the next calendar month and is
   usable for 12 months from then; the unused rest is refunded, up to the cap, by the end of the 13th month after the
   export month (Energa, PGE Energetyka Kolejowa's annex, tax interpretations quoting art. 4b-4c of the RES act).
   Was: usable from the export month itself for 12 months. `NetBillingRules.deposit_next_month = True`. The marginal
   deposit value by month comes from the last 12 lots that expire inside the three-year steady state (it was the
   second year's lots; under the new timing the last of them no longer expires inside it).
3. **Planner prices.** Under hourly balancing a kWh exported in any quarter of a net-export hour is worth the hour's
   mean of max(RCE, 0) x 1.23 x lambda. Every planner (C2's value, C3 to C5, C*, `demo`) and the execution rule that
   charges from PV when export earns nothing use that hourly price. The planners still model the meter per
   quarter-hour; they do not plan for netting inside the hour. The weekly values of the H1/H2 bootstrap use
   hourly-balanced flows.

Checked and unchanged: the refund cap is 30 % of the export value without the 1.23 factor; a negative RCE counts as
zero (art. 4b ust. 2 pkt 2), per quarter-hour; PME2 terms (at least 10 kWh and 2 kWh per kWp; 30 %, 800 PLN/kWh,
16,000 PLN for net billing). PME2's bonus of up to 2,000 PLN for an EU-made battery or inverter is not modelled, so
subsidised NPVs are low by up to that amount for such equipment. Dynamic offers price per quarter-hour since
2025-10-01 and bill hourly-balanced energy, so the hourly mean stays; whether a seller passes negative prices through
differs by offer and stays as modelled (passed through).

Second review (`results/review/answers_round2.md`):
4. **Point 5:** the MPC holds back only the battery exports planned before the plan's next charge
   (`mpc.RESERVE_UNTIL_CHARGE = True`).
5. **Point 6:** C* keeps the pass with the lowest bill plus headline ageing cost, the quantity scored as net value.
6. **Point 9:** a negative monthly energy cost is credited in cash; the deposit is left untouched.
7. **Without results:** demo's imports (1); `review_checks.py` restores the hull switch and takes its netting
   diagnostics with net=False (2, 3); `settle` rejects NaN (10); `parse_rce` needs exactly 92, 96 or 100 rows and
   empty PSE replies are not cached (11); every window start has a guard (12); `NpvTable.optimum` skips NaN (13);
   the unused `kse_fundamentals` is removed (16); `deposit_shadow_price` honours the refund-base flag (17);
   `lcos_check.py` applies PME2's eligibility (18).
8. **Point 4:** each sweep cache directory records a fingerprint of `rcebattery/*.py`, and a sweep refuses a
   directory written by other code. `rerun_all.sh`, started from its first step, moves all caches to
   `data/_before_round2/`.

9. **Capacity charge tiers (added 2026-12-12, 08:45).** The continued source search found that the household
   capacity charge ("opłata mocowa"), left out as a fixed charge, is not fixed: it is a monthly flat rate whose tier
   is set by the year's energy taken from the grid (2026 and 2027, net PLN/month: 4.29 below 500 kWh, 10.31 for
   500-1,200, 17.18 above 1,200 to 2,800, 24.05 above 2,800; URE; VAT added). A battery that cuts grid import can
   move a household down a tier, about 101 PLN a year gross per tier. The bill now adds 12 x the tier's gross rate,
   the tier set by the scored year's hourly-balanced import (`evaluate.CAPACITY_FEE_TIERS = True`). It is an
   accounting term that no planner sees, and it applies alike to every controller and tariff; the bootstrap holds
   it at its yearly value, like ageing. Timing, stated plainly: this item was added after stage 1, stage 2 and the
   C3b test of the round-2 run had finished (07:02 to 08:36) and their results had been looked at; that run was
   stopped at 08:40 during H3 and everything is rerun from the start with this item.

Kept as selected, not re-selected: C3b's options, C4's quantiles, C5's calendar scale and g_ref = g(0.37), C1d's
safety 0.8, the wear elasticities 0.51 and 0.84, the forecast availability of 7 h. They were measured under the
round-1 rules (g_ref on C3b with the over-sized reserve); re-measuring them needs the development protocols again.

Reruns: the steps of `analysis/rerun_all.sh` as in round 1 (about 18-20 h on two cores), then a decomposition on the
five households of the review checks (`analysis/settlement_effect.py`: C0, C1, C3b and C* under the round-1
settlement, hourly balancing only, next-month deposit only, and both), then before/after (round 1 to round 2), the
result in PLAN.md, README, the draft and the article.

## Second review: findings (2026-12-12, 06:40, before any change)

A second outside review raised 19 points; answers in `results/review/answers_round2.md`, checks in
`analysis/review2_checks.py`. The published caches were all written after the corrections (point 4 did not occur).
One real bug moves results: the MPC reserve for planned battery exports counted every export to the end of the
horizon, including energy the plan only charges later, so on many nights C3b did not serve the house. Counting only
the exports before the next planned charge raises C3b's net value by +68 to +130 PLN/yr (median +69, five
households, PV 1.0). The explanation given above for C3b's lower gain (deposit values from C1's ledger) is therefore
withdrawn until a rerun; C3b-g plans no battery exports and is unaffected. Two smaller ones: C* passes chosen by bill
alone instead of bill plus ageing (0 to +29 PLN/yr), and a negative monthly energy cost on the dynamic tariff put into
the deposit instead of credited (a few PLN). Nothing is changed or rerun yet.

## Corrections after the review: result (2026-12-12, 05:45)

All results rerun once with the corrected pipeline (`analysis/rerun_all.sh`, 2026-12-11 09:11 to 2026-12-12 05:30;
the cloud machine restarted twice and the sweeps resumed from their caches). Before and after:
`results/review/before_after.md`. Medians, PLN/yr, 10 kWh, headline ageing; PV 1.0 [1.5].

- **Self-consumption and perfect foresight barely move:** C1 net -513 [-606] (was -522 [-615]); C* - C1 +403
  [+263] (was +391 [+267]). The best of C*'s passes forfeits more deposit (691 [1,485] PLN/yr) than the old second
  plan did (433 [1,326]): a benchmark, not a bound, as registered.
- **C3b gains less:** +274 [+156] over C1 (was +345 [+213]), 72 % [55 %] of C*'s gain (was 88 % [74 %]). With the floor
  at the import price it exports 1,086 kWh a year from the battery (was 727) and forfeits 560 PLN of deposit (was
  496): it plans with C1's deposit values (lambda = 1 at PV 1.0), which do not see that its own exports overflow the
  deposit. The old floor (import + 0.19) held exports back and so made up for that by accident. Deposit learning on
  C3b's own development-year ledger is the consistent fix; it needs the development protocol again and is not done.
- **Hypotheses:** H1 supported at PV 1.0 (C4 - C1 +246, 95 % interval 52 to 491), no longer at PV 1.5 (+127, -53 to
  278; was +162, 13 to 339). H2 not supported (C4 - C3b -20 [-28]). H3 reversed at PV 1.0, not supported at PV 1.5,
  as before. H4 unchanged (calendar share 0.73). H5 holds (NPV -14,311 for the median-load household). H6 supported:
  C5 - C3b +24 [+23], intervals 17 to 33 [15 to 31].
- **Capacity:** median break-even with fade valued 600 [760] PLN/kWh under C1 (was 590 [730]) and 1,020 [950] under
  C3b (was 1,070 [960]); with PME2 750 [760] under C1, since PME2 now excludes most PV 1.5 households.
- **Tariffs and operators:** G12 stays cheapest without a battery for every household, and G12 with grid charging the
  best battery option for every household and operator. Its net gain: -205 [-459] on mean rates (was -227 [-469]);
  per operator -69 (PGE), -73 (Energa), -264 (Enea), -306 (Tauron), -358 (Stoen) at PV 1.0 (was -86 to -362).
- **Cost:** with F = 2,000 the best option (C3b-g on G12) breaks even at 456 PLN/kWh, 627 with PME2 (was 434 and
  705); at the low cost with PME2 its median NPV is -638 PLN, positive for 32 % of households (was +35, 52 %). H5
  holds under the cost model (-16,559 [-16,503]). The 15-year variant, now crediting the life left, gives -13,574
  for C3b-g at median cost (was -15,306).
- **Spread:** at half the spread C3b - C1 falls to +95 at PV 1.0 (was +143); at PV 1.5 it rises to +189, above C*'s
  +153.

## Corrections after the review, design (fixed 2026-12-11, 08:58, before any rerun)

Decision of 2026-12-11, 08:39: every inconsistency found in the review is corrected in the main pipeline, and all
results are rerun. This replaces the fix plan below in one point: the consistent export floor and the marginal wear
cost become corrections of the controllers, not new variants C3c and C3m. The results before the corrections stay
in git (commit 5d49f91) and are set against the new ones in `results/review/before_after.md`. Each result is scored
once with the corrected code; the hypotheses keep their registered wording and are re-read on the new numbers.

Corrections (code, with tests in `tests/test_review_fixes.py`):
1. **LP hull** (Q1-3): the house deficit in the hull row is capped at the battery's power per step.
2. **Netting** (Q10-11): import and export are netted per quarter-hour at the meter (`grid_flows`), standby included.
3. **C*** (Q7-9): up to five plans on the deposit values of the previous plan's own ledger, stopping when a set of
   values repeats; the plan with the lowest scored cost is kept. C* is reported as the perfect-foresight benchmark,
   not as an upper bound.
4. **Causal deposit values** (Q13): every causal controller (C2, C3, C3b, C3b-g, C4, C5) plans with lambda_m from C1's
   steady-state ledger on the development year 2024-10 to 2025-09 (same household, PV size, battery, tariff and, in
   the spread scenarios, the same spread scaling of that year's RCE); `rcebat dev-inputs` builds those inputs. The
   registered second pass of C3 on its own ledger of the scored year is dropped (C3 = C3_naive).
5. **Marginal wear** (Q4-5): the planners' wear cost is the average cost per cycle times the elasticity of the
   ten-year cycle loss to throughput, 0.51 for naumann_lfp lab and 0.84 for lfp_250ah field (measured on five
   households, `analysis/marginal_wear.py`): 0.096 PLN/kWh at the headline (was 0.188). The evaluation of ageing is
   unchanged. The low-wear cost rerun keeps half the planners' wear (0.048).
6. **Export floor** (Q6): battery export where its value reaches the step's import price (1.02 on G11), without wear,
   in C3b, C4 and C5; C2's threshold is likewise the import price. C3b-g still never exports from the battery.
7. **C5 reference SoC** (Q14): g_ref = g(0.37), the median mean SoC of the corrected C3b on the ten development
   households (`analysis/gref_dev.py`, 0.371; was 0.35 from the test period).
8. **Battery power** (Q23): at most 2.2 x the PV power (5 kW, or 0.5C in the sweeps, otherwise).
9. **PME2** (Q27): only for a battery of at least 10 kWh and at least 2 kWh per kWp; 16,000 PLN cap.
10. **15-year horizons** (Q21): credit the life left at year 15 (H3 and cost frameworks), as the residual rule does.
11. **Dynamic tariff** (Q26): the planner prices import at the hourly mean of its price guess, as billed.
12. **Steady state** (Q32): the window repeated by calendar years, not 730 days.
13. **Forecast availability** (Q28): a run counts as out 7 h after its start (was 6 h), the worst case found.
14. **Weather** (Q16): air temperature per hour is the mean of the hour's start and end values; PV_SCALE refitted on
    2010 against PVGIS with that change: 0.980 (was 0.981).
15. **Bootstrap** (Q17): weekly blocks drawn within their season (Dec-Feb, Mar-May, Jun-Aug, Sep-Nov); the ageing
    difference stays at its yearly value. Both intervals are reported with what each resamples (Q18).
16. **RCE rows** (Q12): each row's `dtime` must match the end of the position it is placed at (all 852 cached days
    pass). **Solver** (Q31): highspy 1.16.1 pinned in `requirements-lock.txt`, so CI runs the comparison test.

Kept as chosen on the development data, not re-selected: C3b's options apart from the floor, C4's quantiles (PV 0.25,
load 0.75), C5's calendar scale 1.0 and C1d's safety 0.8. They were selected under the old floor and wear; re-running
the selections would need the development protocols again and is left out.

Reruns, in this order (about 15-18 h on two cores): stage 1; stage 2; C3b; H3 (C1, C3b); spread; tariffs; low-wear
cost reruns; C1d sweep and tariffs; operators and zone layouts; C4; C5; then costs, residual and the review checks
on the new caches. Old caches are moved to `data/_before_review/`. After the reruns: `results/review/before_after.md`,
then the README, the draft and the article.

## Review of 2026-12-11: findings and fix plan (fixed 2026-12-11, 08:10, before any rerun)

An outside review asked 33 questions. Answers with evidence: `results/review/answers.md`; numbers from
`analysis/review_checks.py`. Nothing below has been rerun yet. Published results stand as they are until the
reruns, which are scored once each, in the order listed.

Errata to the text above (no rerun needed):
- "Rules modelled": PME2 is up to 16,000 PLN for the battery of a net-billing prosumer (19,000 per metering point
  includes heat storage and a hybrid inverter), and the call also requires capacity of at least 2 kWh per kWp of PV,
  EMS and island operation. Netting per quarter-hour was registered but not implemented: every result so far bills
  import and export gross.
- Stage 2, C3b and C4: design and results were committed together (bf0c656, 649de44, 2315272); separate design
  commits start with H3 (a67abb4). Commit 115ccc4 used the June 2026 midday RCE minimum, test-period data, in a
  design review.
- C* is a perfect-foresight benchmark, not an upper bound: it oscillates between two deposit plans and keeps the
  second, which is 0-57 PLN/yr (median 47, five households) worse than its best pass.
- g_ref for C5 and λ_m for the MPC controllers came from the scored year (C3b's mean SoC; C1's ledger). λ_m matters
  only at PV 1.5, where every household forfeits deposit.

Code fixes, applied together before the reruns (each with a test):
1. LP hull: cap the house deficit at the battery's power per step (`CAP_DEFICIT_IN_HULL = True`).
2. Netting per quarter-hour in the bill (min of import and export netted), hourly netting as sensitivity.
3. C*: run the deposit iteration for five passes and keep the plan with the lowest scored cost.
4. Causal λ_m: from C1's ledger over the development period, by calendar month; same for g_ref (development mean
   SoC of C3b).
5. Battery power capped at min(0.5C, 2.2 x PV power).
6. PME2 only where capacity >= 10 kWh and >= 2 kWh per kWp; otherwise no subsidy.
7. 15-year NPV: residual value of the replacement battery at year 15, by the residual rule above.
8. Dynamic tariff: the MPC plans on the hourly mean of the price guess, as billed.
9. Steady state shifted by calendar years; RCE rows checked against their `dtime` hour; highspy locked and the
   solver comparison run in CI.

Controller variants, new and not replacing the registered ones (development period by the C3 revision protocol,
then scored once on the test period):
- C3c: C3b with the export floor at the step's import price (wear cancels between export now and house use later).
- C3m: C3b with the marginal wear cost (derivative of the fitted cycle-fade law at the mean throughput) in place of
  the ten-year average; C5 uses the same marginal for cycling.

Reruns, in this order: stage 1 C* (all households), C3b/C4/C5 at PV 1.5 (causal λ), H3, spread, tariffs,
operators, then the cost, residual and NPV tables, which use the caches. The headline in the draft is rewritten
only after the reruns; labels to add now: "under the headline ageing model" on net values, the framework behind
each break-even, "modelled PV", and the two bootstrap intervals with what each resamples.

Expected size (from the checks, before the reruns): 1 under 15 PLN/yr; 2 under 20; 3 about +47 PLN/yr for C*;
5 changes only 20 kWh; 6 removes PME2 from 26 of 74 households at PV 1.0 and 61 of 74 at PV 1.5 for 10 kWh, which
can move the "with PME2" break-evens and the share of households that gain. The negative NPV (H5) is not expected
to change.

## G12 per operator: result (2026-12-10, 23:38)

results/operators/ (`rcebat operators`, about 3 h 15 min on two cores). 25 test households, PV 1.0 first, 1.5 in
brackets; PLN/yr, medians.

| operator | G12 saves vs G11 (no battery) | best option | its net gain | break-even of 10 kWh, PLN/kWh (with PME2) |
|---|---|---|---|---|
| PGE | 289 [298] | C3b-g G12 | -86 [-349] | 720 (1 030) [580 (830)] |
| Energa | 272 [282] | C3b-g G12 | -99 [-362] | 720 (1 030) [580 (830)] |
| Stoen | 223 [225] | C3b-g G12 | -362 [-590] | 540 (770) [430 (620)] |
| Tauron | 192 [201] | C3b-g G12 | -310 [-537] | 570 (820) [470 (670)] |
| Enea | 182 [211] | C3b-g G12 | -286 [-566] | 580 (830) [430 (620)] |

- **G12 is the cheapest tariff without a battery in every area, for every household,** and G12 with grid charging
  (C3b-g) is the best battery option for every household in every area. The earlier mean-rate result holds.
- **The operator matters more than the layout.** In the PGE and Energa areas the battery comes closest to paying:
  -86 and -99 PLN/yr net, with break-even near 720 PLN/kWh, or 1 030 with PME2. In the Tauron, Enea and Stoen areas
  it loses 290-360 and breaks even at 540-580. The reason is the G12 day price the battery displaces: 1.25 PLN/kWh
  in total for PGE and Energa, against 1.03-1.11 elsewhere. The day-night spread that grid charging earns is
  0.62-0.64 there, against 0.38-0.53 elsewhere. Stoen has the narrowest, because E.ON's night energy price is high.
- **Layout:** PGE's seasonal afternoon hours change almost nothing on mean rates (bill -8, C3b-g net +2).
- **Clock basis:** with meter clocks on winter time, the summer zones run one hour later on the local clock. The bill
  without a battery rises by 48 PLN/yr (more evening hours at the day rate), and the battery's net gain improves by
  55 (-172 instead of -227), because it covers those hours.
- Against the prior expectation: the margin of G12 over G11 is smallest for Enea and Tauron, not Stoen. Layout and
  clock moved the bill by tens of PLN, as expected.
- Nothing pays at 1 500-3 000 PLN/kWh in any area, though in the PGE and Energa areas PME2 brings the break-even to
  about 1 030 PLN/kWh.

## G12 per operator, design (fixed 2026-12-10, 20:21, before any operator run)

Why: the tariff runs used one G12 zone layout and rates averaged over operators and sellers. A household buys from
its operator's area, so here each of the five operators gets its own tariff. Sources are the 2026 operator tariffs
and 2026 seller tariffs, checked on 2026-12-10.
- **Zone layouts (night zone):**
  - Tauron, Energa and Stoen: 13-15 and 22-6 all year (Tauron and Energa 2026 tariff extracts; Stoen 2025 extract
    and the E.ON 2026 seller tariff, because the text of Stoen's 2026 tariff could not be read unambiguously);
  - Enea: the tariff sets 8 hours within 22-7 and 2 within 13-17, and leaves the clock hours to the operator; 13-15
    and 22-6 is taken, the hours sources report;
  - PGE: 13-15 and 22-6 from October to March, 15-17 and 22-6 from April to September.
- **Clock basis:** the operator tariffs (Tauron, Enea and Stoen, checked) set meter clocks to winter time and do not
  change them in summer, unless the meter switches zones itself. Main runs use local clock time, as before. A
  sensitivity puts the zones on winter time, so in summer they fall one hour later on the local clock.
- **Rates, gross PLN/kWh:** energy = (seller's net price + excise 0.005) x 1.23. E.ON's prices already include
  excise. Distribution = the operator's variable network rate + quality 0.0408, RES 0.0090 and cogeneration 0.0037.

  | operator (seller) | G11 energy | G11 network | G12 energy day / night | G12 network day / night |
  |---|---|---|---|---|
  | PGE (PGE Obrót) | 0.6187 | 0.43 | 0.7018 / 0.4635 | 0.4937 / 0.0941 |
  | Tauron (Tauron Sprzedaż) | 0.6175 | 0.3031 | 0.6740 / 0.5141 | 0.3494 / 0.0686 |
  | Enea (Enea) | 0.6187 | 0.3021 | 0.7170 / 0.4205 | 0.3418 / 0.1123 |
  | Energa (Energa Obrót) | 0.6175 | 0.4287 | 0.7182 / 0.4678 | 0.4728 / 0.1017 |
  | Stoen (E.ON Polska) | 0.6212 | 0.2881 | 0.6635 / 0.5283 | 0.3130 / 0.0683 |

  G11 energy uses the sellers' G11 prices of 497-498 PLN/MWh net, as reported to the nearest PLN/MWh. PGE's G11
  network rate is known only to 0.01, from a secondary source.
- **Runs:** 25 test households, both PV sizings, 10 kWh / 5 kW, median device, headline wear and ageing. For each
  operator: G11 with C0, C1, C1d and C3b (export floor = import price + wear), and G12 with C0, C1, C1d and C3b-g.
  C3b on G12 is left out; it was best for one household of 25. Layout isolation at PV 1.0, mean rates, with C0, C1,
  C1d and C3b-g: (a) PGE's seasonal layout; (b) the standard layout on winter-time clocks. These are compared with
  the standard layout of the earlier tariff run.
- **Reported:** per operator, the bill without a battery on G11 and G12 and which is cheaper; for each option, the
  gain against the household's cheapest no-battery tariff in its area, net of headline ageing; the best option per
  household; and the break-even price of 10 kWh for the best option (fade proportional, 10 years, with and without
  PME2). The layout effect is (a) and (b) against the standard layout.
- **Prior expectation:** G12 stays the cheapest tariff without a battery in every area, though the margin is
  smallest for Stoen, where E.ON's night energy price is high. C3b-g on G12 stays the best battery option. Layout
  and clock basis move the bill by a few tens of PLN a year.

## NPV with residual value: result (2026-12-10, 20:17)

results/residual/ (`rcebat residual`, seconds; cached runs only). Headline ageing, PV 1.0 first, 1.5 in brackets.
- **Break-even prices barely move.** Median break-even with fade valued, no subsidy: C1 600 [730] PLN/kWh (+10
  [+0]); C1d 710 [740] (+50 [+50]); C3b 1 100 [980] (+30 [+20]). With PME2 the rises are larger: C1 +50 [+20], C1d
  +110 [+85], C3b +60 [+50]. That is within the expected 5-10 % for C1d, but below it for C1 and C3b.
- **Why so small:** after 10 years the battery has little life left above the 80 % threshold. A 10 kWh battery
  under C1 fades 1.79 points a year [1.90], which leaves about 0.1 of the life above the threshold. Small batteries,
  which set C1's break-even at PV 1.5, fade 2.0-2.1 points a year and are below 80 % by year 10, so they carry no
  residual at all. The credit is also discounted over 10 years.
- **C1d's lead over C1 widens:** +110 PLN/kWh at PV 1.0 (from +70), and the reversal at PV 1.5 disappears (+10,
  from -40). Its slower ageing now counts, but C3b stays well ahead.
- **At market prices:** with PME2, some capacity pays at 1 500 PLN/kWh for one household of the 25 under C3b (2 %);
  otherwise nothing pays at 1 500 or 3 000.
- **10 kWh against the cheapest tariff:** the best option (C3b-g on G12, low cost, PME2) goes from +35 PLN (52 % of
  households) to +575 PLN (64 %). Its break-even battery price with F 2 000 and PME2 goes from 705 to 794 PLN/kWh.
  Median and high costs still pay for no one. H5 holds: -15 988 [-16 340] PLN.
- **Against G11 with low cost and PME2,** some capacity pays for more households: C1d 64 % (from 43 %), C3b 88 %
  (from 76 %), C1 20 % (from 11 %), PV 1.0.

## NPV with residual value, design (fixed 2026-12-10, 20:14, before any residual-value calculation)

Why: the 10-year NPV credits nothing for the life left in the battery at year 10, and within 10 years no battery is
replaced. So a controller that ages the battery more slowly gains almost nothing in the NPV, while the net-value
metric prices fade at replacement cost (results/c1d). This sensitivity puts the remaining life into the NPV. It is
accounting only, on the cached runs, with no new simulation.
- **Residual value:** at the horizon, the battery's usable life left above the replacement threshold, valued
  linearly: R = p_repl x K x max(SoH_end - 0.8, 0) / 0.2, discounted from year 10. SoH_end comes from the fade path
  since the last replacement. p_repl follows each framework's own replacement price: 70 % of the capex per kWh in the
  H3 framework (capex c K), and v (1 - 0.03)^10 in the cost framework (F + v K, as the "residual value" finance
  variant already in `Finance`).
- **Reported, against the same numbers without residual value:**
  1. median break-even price on the H3 sweeps (fade valued and proportional, 10 years, with and without PME2): C1
     and C1d on the 74 households, C3b on the 25 of the test sample; K* at 1 500 and 3 000 PLN/kWh;
  2. the 10 kWh options against the cheapest tariff without a battery (C1, C1d and C3b on G11; C3b-g and C1d on
     G12): median NPV in each cost scenario, and the break-even battery price with F = 2 000 and 8 000;
  3. H5 re-read (C1, G11, 10 kWh, median cost, no subsidy).
- No hypothesis is re-tested; earlier result files stay as they are, and this goes to results/residual/.
- **Prior expectation:** after 10 years C1 keeps about 82 % of capacity and C1d about 84 %, so the residual is small
  at 0.10-0.18 of the life above threshold. Break-even prices should rise by about 5-10 %, C1d's lead over C1 should
  widen, and nothing should pay at market prices.

## C1d across capacity, tariffs and cost: result (2026-12-10, 20:12)

results/c1d/ (`rcebat c1d`, about 70 minutes on two cores). Headline ageing, PV 1.0 first, 1.5 in brackets.
- **Break-even price, fade valued:** C1d raises the median break-even from 590 to 660 PLN/kWh at PV 1.0 (74
  households; with PME2 from 760 to 855). At PV 1.5 it lowers it, from 730 to 690. C3b stays well ahead at 1 070
  [960] on the test sample. The rise at PV 1.0 is half the expected 140 PLN/kWh.
- **Why less than expected:** the 10-year NPV of H3 counts no residual value, and no battery is replaced within 10
  years. Slower ageing therefore counts only through the capacity left: C1d fades 1.64 instead of 1.79 points a
  year [1.69 instead of 1.90], about 1.5 [2] points more capacity after 10 years, worth under 15 PLN/yr. The net
  value of the controller tests prices fade at replacement cost instead, and that is where most of C1d's gain lies
  (about 100 of 180 PLN/yr at 10 kWh). The NPV keeps only the bill part: +87 PLN/yr at 10 kWh, PV 1.0. At PV 1.5,
  the bill part is negative for small batteries (2.5 kWh: 206 against 256 PLN/yr), and small batteries set the
  break-even there. The two metrics answer different questions. The net value prices the battery life used up;
  the 10-year NPV without residual value counts only what the owner sees within 10 years.
- **By ageing combination:** at PV 1.0, C1d raises the break-even under all seven combinations, by 60-210 PLN/kWh.
  At PV 1.5 it raises it under the four field and pack combinations and lowers it under the three lab ones.
- **Net value grows with capacity:** C1d - C1 is +76 PLN/yr at 2.5 kWh, +198 at 10 and +244 at 20 [+37, +169,
  +241]. Every household is better off at every capacity from 5 kWh. The mean SoC falls most for small batteries
  (0.38 to 0.18 at 2.5 kWh).
- **No capacity pays at market prices** (1 500 and 3 000 PLN/kWh), under either valuation, with or without PME2.
- **Tariffs:** C1d gains on every tariff. Net of ageing against the cheapest tariff without a battery: G12 -528
  instead of -719 [-634 instead of -837], G11 -606 instead of -805. It is never the best option: G12 with C3b-g
  stays best for 96 % [100 %] of households, at -227 [-469].
- **Cost:** with low cost and PME2, some capacity pays against G11 for 43 % of households under C1d, against 11 %
  under C1 (PV 1.0, K* 10 kWh). Against the cheapest tariff without a battery, 10 kWh under C1d pays for no
  household in any cost scenario. With F 2 000 and PME2 its break-even battery price on G12 is 415 [345] PLN/kWh,
  against 705 [510] for C3b-g.

## C1d across capacity, tariffs and cost, design (fixed 2026-12-10, 18:59, before any of these runs)

Question: delayed charging adds about 180 PLN/yr to self-consumption at 10 kWh (results/c5_test). Does it move the
price at which a battery pays, the best capacity, or the best tariff option? No new hypothesis with a threshold; the
quantities below are reported whatever they show.
- **Capacity sweep:** C1d (safety 0.8, as tested) on all 74 households, at the H3 capacities 2.5-20 kWh with power
  0.5 x capacity, both PV sizings, G11, median device. Fade paths under all seven ageing combinations, as for C1.
  Everything else as in "H3: capacity sweep, design". Reported: median break-even price (fade valued and
  proportional, 10 years, with and without PME2) for C1d against C1 on the 74 households and against C3b on the 25 of
  the test sample; the best capacity K* at 1 500 and 3 000 PLN/kWh; saving and net gain by capacity; the break-even
  under each ageing combination.
- **Tariffs:** C1d at 10 kWh under G12 and the dynamic tariff on the 25 households of the test sample (G11 from the
  sweep), as in "Import tariffs G12 and dynamic, design". The tariff tables are recomputed with C1d among the causal
  options, including the best option per household.
- **Cost scenarios:** C1d on G11 and on G12 added to the 10 kWh options and C1d to the best-capacity table, as in
  "Cost scenarios, design".
- Earlier result files are left as they are; everything goes to results/c1d/.
- **Prior expectation:** at PV 1.0, 183 PLN/yr over 10 years at 5 % is about 1 400 PLN for 10 kWh, so the median
  break-even should rise from C1's 590 to about 730 PLN/kWh, still below C3b's 1 070. No capacity should pay at
  market prices. On G12, C1d should not beat C3b-g, which also charges at the night rate.

## C5 and C1d on the test period: H6 (2026-12-10, 18:41, scored once)

results/c5_test/ (`rcebat c5 --options '{"calendar_scale": 1.0}'`). C5 = D1 on the 25-household test sample,
December 2025 to November 2026, median device; differences net of headline ageing, PLN/yr, median over households,
95 % interval from the weekly block bootstrap; PV 1.0 kWp per MWh first, 1.5 in brackets.

| difference | PV 1.0 | PV 1.5 |
|---|---|---|
| C5 - C3b (**H6**) | +14 (9 to 20) | +18 (10 to 25) |
| C5 - C1 | +359 (103 to 644) | +231 (70 to 386) |
| C1d - C1 | +183 (162 to 222) | +177 (54 to 276) |

- **H6 supported** at both sizings, and the gain is small: 4 % [8 %] of what C3b adds over C1. C5 gives up 14 [18]
  PLN/yr on the bill and saves 27 [35] on ageing; the mean SoC falls from 0.35 to 0.32 [0.38 to 0.34]. One
  household of 25 is worse off at PV 1.0 (-21). C5 recovers 91 % [79 %] of C*'s gain over C1, against 89 % [74 %]
  for C3b.
- **Across ageing models** C5 - C3b stays positive in the median under all seven combinations (+1 to +25 [+3 to
  +37]), so the sign is not model-dependent. It is smallest under `lfp_250ah` with the lab scalar (+1, 68 % of
  households better off), whose calendar term depends least on SoC.
- **C1d**, plain self-consumption with delayed charging, beats C1 for every household under every ageing model:
  bill +84 [+37], ageing +102 [+141]. It recovers 46 % [70 %] of C*'s gain without any battery export, so most of
  what a forecast-driven controller earns at PV 1.5 is available to a rule a stock inverter can run.
- The battery still does not pay: C5's net value is -151 [-405] PLN/yr under the headline model, positive only
  under the two BLAST-Lite models with lab scalars.

## C5: development result and choice (2026-12-10, 17:41, before the test run)

results/c5_dev/ (`analysis/c5_dev.py`). Median over the 10 development households, net of headline ageing, gain over
C1 in PLN/yr (share of C*'s gain): C* +415; D0 (C3b) +308 (85 %); D1 +318 (88 %); D1h +315 (87 %); D2 +322 (82 %);
C1d +176 (43 %).
- **Choice by the registered rule: C5 = D1**, C3b with the calendar cost as derived. D2 had the highest median gain,
  but D1 is within 10 PLN/yr of it with fewer options.
- Against D0, household by household: D1 +12 (range +9 to +13, every household better off), D1h +9, D2 +35 but
  -59 for one household and worse for two of ten. D1 lowers the mean SoC from 0.35 to 0.32 and the ageing cost by
  28 PLN/yr, and gives up 17 PLN/yr on the bill.
- **The prior expectation for C1d was wrong.** It beats C1 by 176 PLN/yr (+62 to +265, every household): 74 on the
  bill and 107 on ageing. Delaying charging exports the morning PV, when RCE is still higher, and stores the midday
  PV, when it is lowest; it does not mainly store the afternoon PV as expected. It stays 156 PLN/yr behind C3b,
  which also sells from the battery in the evening.

## C5: priced calendar ageing and delayed charging, design (fixed 2026-12-10, 17:07, before any C5 run)

Why: calendar ageing is about three quarters of C3b's fade, but the LP prices only cycle wear
(`ageing.wear_cost_per_kwh`). C3b already waits to charge (mean SoC 0.35 against C1's 0.48), but only as a side
effect of the export floor. Collath et al. (2023) price calendar ageing in the optimiser; Angenendt et al. (2018)
delay charging with a rule. C5 tests the first on top of C3b; a rule in the spirit of the second is run beside it.
- **Calendar cost in the LP.** In `ageing.naumann_life` the calendar loss after the life L is
  C = sqrt(sum (k_T k_SoC)^2 dt). With the one-year path repeated for 10 years, one quarter-hour at SoC s changes
  the annual ageing cost (K c_repl / 0.2 x C / 10, as scored) by A g(s), with g = k_SoC^2 and
  A = (K c_repl / 0.2) k_T dt / (2 sqrt(L g_ref)). Inputs: k_T at 20 C (self-heating left out of the cost, kept in
  the scoring), L = 10 years, g_ref = g(0.35) = 0.351 (C3b's mean SoC on the test period), c_repl = 1 400 PLN/kWh.
  For 10 kWh, A = 0.0334 PLN per quarter-hour. The LP needs a convex cost, so g is replaced by its lower convex
  envelope on SoC 0.05-1.00 (from g on a 0.05 grid): slope 0.42 per unit of SoC up to 0.70, rising to 3.5 above
  0.95. Holding one kWh for a day then costs 0.135 PLN below 70 % SoC and 1.13 PLN above 95 %. It enters the LP as
  one epigraph variable per step (cost >= each line of the envelope). The cycle wear cost stays as in C3b.
- **Development variants** (data, households, device, headline ageing and scoring as for C3b and C4):
  D0 = C3b (reference); D1 = C3b + calendar cost; D1h = C3b + half the calendar cost; D2 = D1 without the
  executor's rule that charges from PV whenever RCE <= 0 (charging then follows the plan, or a SoC behind plan).
  Reported beside them, not a candidate for C5: **C1d**, C1 with forecast-based delayed charging. PV surplus
  charges the battery only once 0.8 x the forecast PV surplus left in the local day (PV forecast as in C3, load =
  the previous seven days' profile) no longer exceeds the room left in the battery; otherwise exactly C1.
- **Selection:** among D1, D1h and D2, the highest median net-value gain over C1 on the development households;
  within 10 PLN/yr of the best, the fewest options (D1 and D1h before D2), then D1 before D1h. The chosen variant
  is C5 and is tested once even if it does not beat D0 on the development data; that result is reported.
- **Test, once:** C5 and C1d on the stage 2 test sample (25 households), both PV sizings, with C1 and C3b rerun
  alongside for the weekly series. **H6** (registered now): C5 earns more net value than C3b after headline ageing.
  Weekly block bootstrap as for H2; supported if the 95 % interval of the median lies above zero. The cost is
  derived from the headline model, so the other six ageing combinations are the out-of-model check: if the sign of
  C5 - C3b changes across them, the result is reported as model-dependent. Reported without a threshold: C1d - C1,
  C5 - C1, share of C*'s gain, mean SoC, equivalent full cycles, calendar share, bill and ageing parts.
- **Prior expectation:** C3b already keeps the SoC below 0.7 most of the time, so the gain from D1 should come from
  timing within the day and be small. C1d probably loses on the bill, because it fills the battery with afternoon PV
  (higher RCE) and exports the midday PV (lowest RCE), so its calendar saving may not pay for that.

## Cost scenarios, design (fixed 2026-12-10, 14:32, before any cost run)

The registered scenarios: battery capex (low, median, high from the price index), discount rate, replacement at 80 %
(sensitivity 70 %) state of health, PME2. The proportional 2 000 PLN/kWh used so far is replaced by a fixed and a
per-kWh part, because the inverter and the installation do not scale with capacity.
- **Installed cost** C(K) = F + v K (gross PLN, K > 0):
  - **low:** F 2 000, v 700. A budget low-voltage battery added to PV that already has a hybrid inverter with backup;
    only the installation is fixed;
  - **median:** F 8 000 (hybrid inverter about 5 500, installation about 2 500), v 1 400;
  - **high:** F 8 000, v 2 400.
  For 10 kWh that is 9 000, 22 000 and 32 000 PLN. Sources, 2026:
  - Polish retail: a 10 kWh battery for 7 000-20 000 PLN plus 2 000-5 000 for installation; 20 000-24 000 PLN
    installed for budget brands and 24 000-32 000 for the popular ones; a budget hybrid inverter about 5 500 PLN;
  - B2B hardware (sun.store Battery Index, October 2026): low-voltage 92.6 EUR/kWh, a floor under v.
- **Replacement** below 80 % state of health: the battery only, v K (1 - g)^t, with the price falling g = 3 % a year
  in real terms (0 % and 6 % as sensitivities). BNEF's 2025 survey put stationary packs at 70 USD/kWh, 45 % below
  2024; retail prices fall more slowly.
- **Finance:** 5 % real, 10 years, no residual value (central). Sensitivities:
  - discount rate 3 % and 8 %;
  - 15 years;
  - replacement at 70 %;
  - a residual value of the battery at the horizon, v K (1 - g)^T x (SoH_T - 0.8) / 0.2, the share of its usable life
    left.
  PME2: min(30 % of C(K), 800 K, 16 000) for K >= 10 kWh.
- **Savings:** no new simulations except one.
  - G11 sweeps of H3: C1 on 74 households and C3b on 25, 0-20 kWh, fade valued through the household's own saving
    curve (H3's primary valuation);
  - the best tariff option of the tariff run, G12 with C3b-g, at 10 kWh against the cheapest no-battery tariff
    (fade proportional, no curve);
  - **one rerun:** G11 C3b and G12 C3b-g at 10 kWh on the test sample, re-planned with the low scenario's wear
    cost (0.094 instead of 0.188 PLN/kWh), because a cheaper battery should be cycled harder. In the low scenario
    these reruns replace the original runs; their ageing is valued as usual.
- **Reported** (descriptive; H5 is re-read under the new cost model, median scenario, without PME2, C1, 10 kWh):
  - per option, cost scenario and PME2: the median NPV at each household's best capacity K*, the share of
    households with a positive NPV, and the distribution of K*;
  - a tornado of the sensitivities around the median scenario for the best option at 10 kWh;
  - the break-even battery price v* per kWh for 10 kWh, given each scenario's F.

## Cost scenarios: result (2026-12-10, 15:10)

results/costs/ (`rcebat costs`; the low-wear reruns by `analysis/cost_rerun.py`, about 37 minutes). 10 kWh against
the household's cheapest tariff without a battery, median NPV in PLN (share of households with a positive NPV),
central finance, PV 1.0 [1.5]:

| option | low | low + PME2 | median + PME2 | high + PME2 |
|---|---|---|---|---|
| C1 on G11 | -5 922 (0 %) | -3 222 (0 %) | -12 322 (0 %) | -20 922 (0 %) |
| C3b on G11 | -4 073 (0 %) | -1 373 (8 %) | -10 473 (0 %) | -19 073 (0 %) |
| C3b-g on G12 | -2 665 (8 %) [-4 030] | +35 (52 %) [-1 330 (16 %)] | -9 065 (0 %) | -17 665 (0 %) |

- **The fixed part decides.** If the household has to buy a hybrid inverter and pay for installation (F = 8 000), no
  battery price makes 10 kWh pay without PME2. Even with PME2 the battery would have to cost about 105 PLN/kWh
  (median household, best option). With F = 2 000 (PV already on a hybrid inverter with backup), the break-even
  battery price is 434 PLN/kWh, or 705 with PME2, for the best option at PV 1.0. The low scenario's 700 PLN/kWh
  sits just there: the median household breaks even (+35 PLN) and half the households gain.
- **Median and high cost: nothing pays** for any household, controller, tariff or subsidy. H5 holds under the new
  cost model: C1, G11, 10 kWh, median cost, no subsidy, -16 669 [-16 546] PLN for the median of 74 households.
- **Against G11 instead of the cheapest tariff** the picture looks better: with low cost and PME2, some capacity
  pays for 76 % of the C3b households (K* 10 kWh). Most of that gain comes from the tariff switch the household could
  make without a battery.
- **Re-planning with the low scenario's wear cost (0.094 instead of 0.188 PLN/kWh) hardly matters:** under 100 PLN of
  NPV. The G12 spread (0.54 PLN/kWh) dwarfs either wear cost, so grid charging barely changes.
- **Finance:**
  - the discount rate (3-8 %) moves NPV by under 1 000 PLN;
  - within 10 years no battery reaches 80 %, so the replacement threshold and the battery price decline do
    not matter;
  - 15 years makes C1 worse, because a replacement in year 11-12 costs more than five more years save. It makes
    the best option at PV 1.0 slightly better;
  - a residual value for the battery's remaining life adds about 600-1 100 PLN.

## Import tariffs G12 and dynamic, design (fixed 2026-12-10, 12:58, before any tariff run)

The registered import tariffs: (a) fixed seller price with G11 distribution, the main run so far; (b) a dynamic
seller price on the day-ahead market with G12 distribution. Added here: (c) fixed two-zone G12, the tariff most
households with a battery can pick without a smart meter contract. All rates are 2026, gross (VAT 23 %, excise in
the energy price), means over the sellers and operators. G11 is built the same way, so the three are comparable.
- **G12:** cheap zone 13:00-15:00 and 22:00-6:00 every day. That is the layout of Tauron, Energa, Stoen and Enea's
  usual hours; PGE moves the afternoon hours to 15:00-17:00 from April to September. Energy: day 0.7027, night
  0.4665 PLN/kWh, the mean of the 2026 URE tariffs of PGE Obrót, Tauron Sprzedaż, Enea and Energa Obrót (net
  0.5656/0.3718, 0.5430/0.4130, 0.5779/0.3369, 0.5789/0.3753). Distribution: day 0.4476, night 0.1425: the mean
  variable network rate of PGE, Tauron, Enea, Energa and Stoen (gross day 0.4937, 0.3494, 0.3418, 0.4728, 0.3130;
  night 0.0941, 0.0686, 0.1123, 0.1017, 0.0683), plus quality 0.0408, RES 0.0090 and cogeneration 0.0037. The
  same construction gives 0.40 for G11, the value used so far. Day total 1.150 against G11's 1.02; night 0.609.
- **Dynamic:** energy = (day-ahead price of the hour + excise 0.005 + seller component 0.082) x 1.23, the formula of
  Enea's 2026 "Ceny Dynamiczne MAX" price list. Negative prices pass through, as in that formula. The day-ahead
  price is taken as the hourly mean of quarter-hour RCE. This is an assumption: RCE comes from the day-ahead
  coupling price, but the TGE series was not checked against it. Distribution G12 as above. Fixed monthly fees,
  including the seller's trading fee, are left out here as everywhere.
- **Controllers** on the 25-household test sample, both PV sizings, 10 kWh / 5 kW, median device:
  - C0 and C1;
  - C3b with the tariff's import price. Its export floor becomes the import price of the step plus the headline wear
    (1.21 under G11, as before). Under the dynamic tariff C3b knows import prices exactly as it knows RCE: today,
    tomorrow from 15:00, persistence before;
  - C3b-g: grid charging allowed, battery export forbidden. Charging from the grid to serve the house later is
    lawful; charging from the grid to export stays excluded, as registered;
  - C* and C*-g, the same two variants with perfect foresight (headline wear, deposit values from C1's ledger).
  Baseline G11: C0, C1 and C3b from the H3 sweep and C* from the spread runs (the same code). Grid charging has no
  use on a flat tariff.
- **Reported:**
  - the bill without a battery under each tariff, and which tariff is cheapest per household;
  - for each tariff and controller: the saving against C0 under the same tariff, and against the household's
    cheapest tariff without a battery. The latter is the battery's own value, since a household can switch
    tariffs without buying one;
  - the net value after headline ageing;
  - the break-even battery price for 10 kWh (fade proportional, 10 years, without and with PME2) of the best
    controller under each tariff, against the cheapest no-battery tariff;
  - battery export, grid charging and cycles.
  Descriptive; no hypothesis was registered on tariffs.

## Import tariffs: result (2026-12-10, 14:26)

results/tariffs/ (`rcebat tariffs`, about 85 minutes on two cores). The G11 rows reproduce the earlier runs (C1 739,
C3b 982, C* 1 081 PLN/yr at PV 1.0). Medians over 25 households, PLN/yr, PV 1.0 [1.5]:

| | G11 | G12 | dynamic |
|---|---|---|---|
| bill without a battery | 1 444 [958] | 1 218 [647] | 2 185 [1 022] |
| best causal controller, gain vs the cheapest no-battery tariff | C3b 709 [466] | C3b-g 921 [729] | C3b-g 688 [692] |
| same, net of headline ageing | -428 [-688] | -227 [-469] | -562 [-623] |
| break-even of 10 kWh, PLN/kWh (with PME2) | 490 (700) [320 (450)] | 630 (900) [490 (710)] | 470 (670) [470 (670)] |

- **Without a battery, G12 is the cheapest tariff for all 25 households at both sizings.** It saves 226 [311] PLN/yr
  against G11. A PV household imports mostly in the evening and at night, and from 22:00 the night rate (0.609)
  applies. The dynamic tariff is the dearest: imports fall in hours when the day-ahead price is high. In two households
  checked, the import-weighted price was 0.67-0.69 PLN/kWh against a mean of 0.57 over the year, while the 2026
  regulated tariff charges 0.50 net. It also
  has to beat a regulated price set below the market.
- **With a battery the best choice is G12 with grid charging (C3b-g)** for 24 of 25 households at PV 1.0 and all at
  PV 1.5. It charges about 870 [615] kWh a year from the grid at the night rate and serves the day zone. That beats
  C3b's battery exports under G12 for 60 % [100 %] of households. The best option still loses 227 [469] PLN/yr once
  ageing is counted, and 10 kWh breaks even at 630 PLN/kWh (900 with PME2), well below 1 500-3 000.
- **On the dynamic tariff the battery saves most against its own tariff** (C3b-g 1 697 PLN/yr at PV 1.0), because the
  tariff without a battery is so dear. Against the household's cheapest option it adds less than under G12. C3b's
  export floor (the step's import price plus wear) forbids battery export under this tariff, as the import price
  always exceeds the export value. C*, which has no such floor, exports 900 kWh.
- **Measured against G11 as the status quo,** part of what a battery seems to earn is the tariff switch, which a
  household can make for free.
- Caveats: the day-ahead price is taken as RCE (not checked against TGE); one zone layout (PGE moves the afternoon
  hours in summer); fixed charges, including the dynamic seller's trading fee, left out; German load profiles.

## Spread compression (question 3), design (fixed 2026-12-10, 09:41, before any scenario run)

Question 3 asks how sensitive the answers are to the RCE spread compressing as storage spreads. The registered
scenarios scale the evening-minus-midday spread down by 25 % and 50 %.
- **Scaled prices:** RCE' = daily mean + f x (RCE - daily mean), per local day, with f = 0.75 and 0.50. The daily mean
  stays and every intra-day difference shrinks by the same share. On the test period f = 0.50 halves the median
  daily max-minus-min (0.72 to 0.36 PLN/kWh), and the share of negative quarter-hours falls from 3.4 % to 0.6 %. The
  import tariff is unchanged. Everything that sees prices sees the scaled series: C*'s foresight, C3b's known and
  persisted prices, the deposit ledger.
- **Runs:** the 25-household test sample, both PV sizings, median device. C0; C1 and C3b at 2.5, 5, 7.5 and 10 kWh
  (0.5C); C* (headline wear) at 10 kWh. Baseline (f = 1): C1 and C3b from the H3 sweep (the same runs), C1 and C* at
  10 kWh rerun. Fade paths over 15 years under the three Naumann combinations.
- **Reported** (descriptive, as question 3 has no hypothesis): (a) at 10 kWh, median over households, the bill
  saving of C1, C3b and C*; C3b - C1 and C* - C1 net of headline ageing (the net value of H1) with a 95 % interval
  of the median from resampling households; the share of C*'s gain that C3b recovers. (b) The break-even price with
  fade valued (H3's primary valuation), 10 years, without and with PME2, for C1 and C3b. (c) Whether any capacity
  pays at 1 500-3 000 PLN/kWh.
- **Deviation, for compute:** capacities only up to 10 kWh. The baseline break-even is recomputed on the same four
  capacities, so the scenarios compare like with like.

## Spread compression (question 3): result (2026-12-10, 12:52)

results/spread/ (`rcebat spread`, about 2 h 40 min on two cores). The first launch was stopped after 30 minutes: a
mislabelled job made the main process fail on its first result, and nothing from it was kept. The baseline
reproduces the H3 sweep (C1 at 10 kWh identical) and stage 1's C* to within 0.5 PLN/yr. Medians over the 25
households, 10 kWh, PLN/yr, spread 100 % / 75 % / 50 %:

| | PV 1.0 | PV 1.5 |
|---|---|---|
| C3b - C1, net of ageing | +347 / +245 / +143 | +213 / +215 / +199 |
| C* - C1, net of ageing | +389 / +259 / +144 | +261 / +211 / +192 |
| C1 bill saving | 739 / 653 / 648 | 738 / 557 / 496 |
| break-even C3b, fade valued (PLN/kWh) | 1 070 / 770 / 510 | 960 / 580 / 460 |
| break-even C1, fade valued (PLN/kWh) | 580 / 520 / 610 | 720 / 510 / 440 |

- **The value of control scales with the spread at PV 1.0:** C3b's gain over self-consumption falls by 29 % and 59 %,
  in step with perfect foresight's, of which C3b keeps 89-97 %. At half the spread, C3b's bill saving (604) is below
  C1's (648), so its whole lead is slower calendar ageing (mean SoC 0.31 against 0.48). It still forfeits deposit
  (289 PLN/yr) because it plans on C1's deposit values. At PV 1.5 the gain hardly moves. C* plans with cycle wear
  only, not calendar ageing, so net of ageing C3b can match or beat it there.
- **Self-consumption loses too:** a higher midday price makes the stored kWh worth less as an export forgone. At
  half the spread the no-battery household's credit starts to exceed what its purchases use (deposit value 0.94),
  which props C1 up at PV 1.0, most for small batteries (2.5 kWh saves 213 PLN/yr against 136).
- **Break-even:** with half the spread the forecast-driven controller no longer raises the price a battery can bear
  above plain self-consumption (510 against 610 PLN/kWh at PV 1.0).
- **No capacity pays at 1 500-3 000 PLN/kWh in any scenario,** with or without PME2.
- **Answer to question 3:** the economic verdict is robust to spread compression and only gets firmer. The value of
  forecast-driven control is not: at PV 1.0 it shrinks roughly in proportion to the spread.

## H3: capacity sweep, design (fixed 2026-12-10, 06:07, before any sweep run)

H3 as registered: the NPV-optimal capacity with ageing priced is smaller than without (question 2: which capacity
maximises NPV, with and without PME2).
- **Runs:** the stage 2 test period (scored 2025-12-01 to 2026-11-30), median device, PV 1.0 and 1.5 kWp per MWh.
  Capacities 0, 2.5, 5, 7.5, 10, 12.5, 15 and 20 kWh at 0.5C (power = capacity / 2 h, so 10 kWh keeps its 5 kW);
  the median device's standby and part-load losses do not scale with size. Controllers: **C1 on all 74 households
  (primary)**: what households run, with no ageing in its decisions, so only the valuation differs; **C3b** (export
  floor 1.2079 PLN/kWh, deposit values from C1's ledger at the same capacity) on the 25-household test sample
  (secondary; its floor contains the wear cost at 2 000 PLN/kWh and is not re-planned per price). Fade paths from each
  run's SoC path over 15 years with self-heating; all seven ageing combinations for C1, the three Naumann ones for C3b.
- **Valuations** of the same runs. NPV at 5 %, capex c PLN/kWh proportional to capacity, replacement at 70 % of the
  initial capex when the state of health falls below 80 % (the fade path then restarts):
  - **none:** the saving S(K) every year, no fade, no replacement;
  - **fade, valued (primary):** year y earns S(K x SoH in the middle of year y), with S read from the household's own
    sweep (monotone cubic interpolation through 0 and the seven capacities). A lost kWh of capacity costs what it
    would have saved, which is little for a battery larger than the household's surplus (review item 3);
  - **fade, proportional:** S(K) x SoH, as `economics.npv` in stage 1;
  - **cost of capacity:** S(K) less 0.7 c K x mean yearly fade / 20 %, the net value used for H1 and H2.
- **Optimum:** K* = the capacity with the highest NPV per household, ties to the smaller (K* = 0 where nothing pays).
  Prices scanned: 250, 500, 750, 1 000, 1 250, 1 500, 2 000, 2 500 and 3 000 PLN/kWh; 1 500-3 000 is the registered
  market range. The scan below it is added because stage 1 found the NPV of 10 kWh negative in all 320 combinations,
  so at market prices K* may be 0 under every valuation, which would leave H3 undecided. Without and with PME2 (a
  step at 10 kWh). 10 years; 15 years as a sensitivity.
- **Verdict** (C1, primary valuation against none, headline ageing, 10 years, without PME2, each PV sizing): at
  every scanned price where the median K* without ageing is positive, count households whose K* moves down and up.
  H3 is supported if more move down than up at every such price, reversed if more move up at every such price,
  and not supported otherwise. Medians are reported beside. The other valuations, ageing models, PME2, 15 years and
  C3b get the same count, reported but not used for the verdict.
- **Also reported:** S(K), cycles, mean SoC and fade by capacity; NPV by capacity at 2 000 PLN/kWh with and without
  PME2; the break-even price (the highest price at which some capacity has positive NPV) per valuation.
- **Approximations:** the SoC path of the new battery is used for all ten years (a faded battery cycles deeper); a
  faded battery keeps its power while the interpolated S uses the sweep's 0.5C; no residual value at the horizon;
  installation and inverter costs are not split into a fixed part.

## H3: result (2026-12-10, 09:27)

results/h3/ (`rcebat h3`, about 3 h 15 min on two cores). Each 10 kWh point reproduces the earlier stages (C1 median
saving 734 [739] PLN/yr as in stage 1, C3b 982 [800] as in results/c4_test).
- **H3 by the registered rule: not supported.** At PV 1.0 the result is reversed. At the prices where a battery pays
  without ageing (250 and 500 PLN/kWh), valuing fade moves K* up for more households than down: 24 up and 0 down at
  250, 9 up and 5 down at 500. At PV 1.5 it is mixed: up at 250 and 500, but at 750, 29 households move down and none
  up. Median K* is unchanged at every price except 750 at PV 1.5 (5 to 0 kWh).
- **Why.** Valued fade costs S(K) - S(K x SoH). Each household's saving curve flattens with capacity: under C1 at
  PV 1.0 the median saving is 421 PLN/yr at 5 kWh, 734 at 10 and 816 at 20. So a large battery loses little when it
  fades, and a margin of capacity is worth buying when the battery is cheap. Near the break-even price, fade erases
  the thin margin and K* drops to 0. Pricing ageing lowers the price at which a battery pays (median break-even,
  C1 at PV 1.0: 670 PLN/kWh without fade, 590 with it), but it does not make the bought battery smaller.
- **The conventional valuation points the other way.** With the saving scaled by state of health ("proportional",
  as in stage 1), H3 is supported at both sizings: it values a lost kWh at the average saving per kWh rather than
  the marginal one. "Cost of capacity" also supports H3, but as built here it charges the capital twice (capex up
  front plus replacement cost x fade, with no residual value), so it is biased towards small batteries. Found after
  the run; reported, not used. Across ageing models the valued count is mixed: reversed under three more combinations at
  PV 1.0, supported under naumann pack (both sizings) and naumann field (PV 1.5). C3b: not supported at either sizing.
- **Question 2: no capacity pays at market prices.** From 1 500 to 3 000 PLN/kWh, K* = 0 for every household under
  every valuation, with or without PME2, for C1 and for C3b. Median break-even price with fade valued: C1 590 [730]
  PLN/kWh, C3b 1 070 [960]; without fade 670 [840] and 1 200 [1 070]. The forecast-driven controller nearly doubles
  the price a battery can bear, most at small sizes: C3b saves 385 PLN/yr with 2.5 kWh where C1 saves 132.
- Small batteries carry the device's fixed standby: 87 kWh a year at 2.5 kWh under C1 (about 90 PLN), some 40 % of
  their saving before standby.

## C4: development protocol (fixed 2026-12-09, 20:29, before any C4 run)

C4 = C3b (export floor 1.21 PLN/kWh, deposit values from C1's ledger) planned on quantile forecasts, as registered
("scenarios or guard bands"). Development data, households, device, ageing and scoring as for C3b.
- **Quantiles, causal:** PV = point forecast x the q-quantile of observed / forecast PV (2-day lead, bias-corrected)
  over daylight quarter-hours of the previous 30 days; load = q-quantile of the previous 14 days per local
  quarter-hour.
- **Variants:** Q0 = C3b (point, reference only); QG25 = plan with PV q25 and load q75 (guard bands); QG10 = PV q10
  and load q90; QS3 = three scenarios (weights 0.25 / 0.5 / 0.25: PV q10 with load q90, both medians, PV q90 with
  load q10) in one LP sharing the SoC at the end of the executed hour, the median scenario's plan executed.
- **Selection:** among the quantile variants only (C4 must use quantiles to test H2), the highest median net-value
  gain over C1 on the development households; within 10 PLN/yr of the best, guard bands before scenarios and the
  milder band first. The development result of Q0 is reported beside it, whatever it shows.
- **Test, once:** the chosen C4 on the stage 2 test sample, both PV sizings, with C1 and C3b rerun alongside for the
  weekly series. **H1:** C4 - C1 net of ageing; 95 % interval of the median over households from a weekly block
  bootstrap (53 blocks of one week resampled jointly for all households, each household's weekly linearised bill
  difference re-centred on its exact steady-state difference, ageing difference held fixed). **H2:** C4 - C3 (the
  registered C3 of stage 2, household-level interval) and C4 - C3b (same weekly bootstrap; the clean quantile-versus-
  point comparison). Deviation: H1 is tested on the 25-household sample, not all 74, for compute.

## C4: development result and choice (2026-12-09, 21:12, before the test run)

results/c4_dev/ (`analysis/c4_dev.py`). Median over the 10 development households, net of headline ageing, gain over
C1 in PLN/yr (share of C*'s gain): C* +415; Q0 (C3b, point) +308 (85 %); QG25 +292 (78 %); QG10 +194 (47 %);
QS3 +117 (27 %; it cycles least, 94 EFC a year, and buys most from the grid). A first attempt stopped when the direct
HiGHS call on a scenario LP ended with status "Unknown"; with a retry through scipy every LP solved (no hour fell
back to the point plan) and the run was repeated from the start.
- **Choice by the registered rule: C4 = QG25**, C3b planned with PV at its 25 % quantile and load at its 75 %
  quantile. No other quantile variant came within 10 PLN/yr.
- On the development data no quantile variant beat the point forecast (Q0); H2 is still tested once on the test
  period as registered.

## C4 on the test period: H1 and H2 (2026-12-09, 22:03, scored once)

results/c4_test/ (`rcebat c4`). C4 = QG25 on the 25-household test sample, December 2025 to November 2026, median
device, headline ageing; differences net of ageing in PLN/yr, median over households, 95 % interval.

| difference | PV 1.0 | PV 1.5 | interval from |
|---|---|---|---|
| C4 - C1 (**H1**) | +316 (63 to 599) | +162 (13 to 339) | weekly block bootstrap |
| C4 - C3 (**H2**, registered C3) | +182 (149 to 242) | +100 (66 to 126) | households |
| C4 - C3b (**H2**, quantile vs point) | -27 (-43 to -13) | -37 (-62 to -18) | weekly block bootstrap |
| C3b - C1 | +347 (91 to 629) | +213 (53 to 368) | weekly block bootstrap |

- **H1 supported** at both sizings: C4 beats self-consumption after ageing for all 25 households. C4 recovers 81 %
  [62 %] of what perfect foresight adds over C1.
- **H2 against the registered C3: supported** (+182 [+100], every household). That gain comes from the export floor
  of the C3 revision, not from quantiles. **H2 as the clean quantile-versus-point comparison: not supported, the
  opposite holds.** C4 loses 27 [37] PLN/yr to C3b, and every household is worse off (range -105 to -10 at PV 1.0).
  The guard bands keep the battery fuller (mean SoC 0.38 vs 0.35), which costs 19 [22] PLN/yr in calendar ageing,
  and sell slightly less, which costs 7 [15] on the bill. The ranking holds under all seven ageing combinations.
  This matches the development run, where the point forecast also won.
- C4 does not change the sign of the battery's value: net value -212 [-465] PLN/yr under the headline model,
  positive only under the two lab-scaled BLAST-Lite models.
- C3b was rerun with the exact floor (1.2079 rather than 1.21), so C3b - C1 here is +347, against +345 in
  results/c3b_test; the difference is rounding.

## C3b on the test period: result (2026-12-09, scored once)

results/c3b_test/summary.md (`rcebat c3b --options '{"export_floor": 1.21}'`). Test sample of 25 households,
median device, net of headline ageing; PV 1.0 kWp per MWh first, 1.5 in brackets.
- **C3b - C1: +345 (+213) PLN/yr**, 95 % interval of the median 336 to 361 (185 to 227), better for every household;
  88 % (74 %) of C*'s gain, against 37 % (15 %) for the registered C3 and 68 % (15 %) for C2. C3b - C3: +213 (+144).
- **Where it comes from:** bill +258 (+54), ageing cost lower by 88 (142) PLN/yr. C3b waits to charge, so the mean SoC
  falls from 0.48 to 0.35 (0.54 to 0.38) and calendar ageing with it; C* plans only the cycle wear and charges
  less carefully, which is why C3b gets so close to it. At PV 1.5 most of the gain is ageing, so it rests on the
  calendar part of the ageing model.
- **Across ageing models** the gain over C1 stays positive for every household: +314 to +375 (+138 to +260) PLN/yr
  over the seven model-scenario combinations.
- **The battery still does not pay:** C3b's net value under the headline model is -166 (-425) PLN/yr; it is positive
  only under the BLAST models as identified in the lab (+330 to +482 at PV 1.0).
- The development period had hourly RCE; the choice carried over to the quarter-hour test period.

## C3 revision: development result and choice (2026-12-09, 18:30, before the test run)

results/c3_dev/ (`analysis/c3_dev.py`). Median over the 10 development households, net of headline ageing, gain over
C1 in PLN/yr (share of C*'s gain): C* +415; V0 (C3 as registered) -25 (-6 %); V1a -16; V1b +125 (30 %);
V2 +308 (85 %); V3 -19; V4a +278 (76 %); V4b +269 (71 %). Deposit learning on V4a made no difference (with the export
floor nothing is forfeited, so every ledger gives lambda = 1).
- **Choice by the registered rule: C3b = V2**, C3 with battery export allowed only where its value reaches the
  import price plus wear (1.21 PLN/kWh), deposit values from C1's ledger, one pass. No other variant came within
  10 PLN/yr of V2.
- Reading: on a second period and other households the registered C3 does not beat plain self-consumption; the
  loss comes from selling stored energy at prices below what the house later pays for it. The terminal value helps
  only at its full level, the nowcast not at all, and adding them to the export floor costs about 30 PLN/yr.

## Backtest stage 2: results (2026-12-09)

Full tables in results/backtest_stage2/summary.md. Net value after headline ageing, median device, PLN/yr; PV 1.0
kWp per MWh first, 1.5 in brackets.
- **C2 (price rule), all 74 households:** +276 (+38) over C1, 95 % interval of the median 267 to 287 (28 to 44);
  better for 100 % (85 %) of households. It exports 643 (230) kWh a year from the battery, only at the highest prices.
- **C3 (MPC on forecasts), sample of 25:** +135 (+37) over C1, interval 102 to 176 (27 to 79), better for every
  household (92 %). Share of C*'s gain recovered: 37 % (15 %); the naive deposit variant 45 % (13 %); C2 68 % (15 %).
- **Why C3 trails the simple rule at PV 1.0:** C3 exports 1 062 kWh a year from the battery (C* 701, C2 642) and then
  buys about 750 kWh more for the house than C2 or C* (2 285 against 1 540 and 1 546 kWh). Likely causes, not yet
  tested: stored energy is worth nothing at the end of the planning horizon, so the plan sells what the night after
  next would have used; PV forecasts are at least 18 hours old (only archived runs of the previous day or earlier
  are used); and learning the deposit value from the previous year's own ledger overshoots (`C3` exports less than
  `C3_naive` yet saves less, possibly because months marked as overflowing at 0.24 stop overflowing once
  exports fall).
- **The ordering holds across ageing models** at PV 1.0 (sample): C1 < C3 < C2 < C* in all seven combinations; at
  PV 1.5 the causal controllers are within about 60 PLN/yr of each other and C* stays well ahead.
- **At PV 1.5 control adds little without foresight** (about 40 PLN/yr): exports land in months whose deposit lot
  already overflows, where an extra PLN of credit is worth 0.24. C* knows which months those are; the causal
  controllers do not.
- **Not changed after seeing these results.** A revised C3 (terminal value for stored energy, fresher forecasts, a
  damped deposit-learning rule) has to be registered first and developed on another period, e.g. October 2024 to
  September 2025 (hourly RCE), before it is scored on this one.

## Backtest stage 1: results (2026-12-09)

Full tables in results/backtest_stage1/summary.md. Medians over the 74 households; PV 1.0 kWp per MWh first, 1.5 in
brackets; `median` device; headline ageing (`naumann_lfp`, `lab`) unless stated.
- **Inputs:** mean RCE 0.569 PLN/kWh, 3.8 % of quarter-hours negative, median daily evening-maximum minus
  midday-minimum spread 0.69 PLN/kWh; PV 1 200 kWh/kWp.
- **Bill saving against C0:** C1 734 (739) PLN/yr; C* with the headline wear cost 1 106 (945). Device matters: C1
  saves 801 on the best and 531 on the worst device at PV 1.0.
- **Ageing cost** 1 250 (1 331) PLN/yr under C1, 73 % of it calendar ageing, so it is paid whether the battery
  works or not. Net value after ageing: C1 -522 (-615), C* -114 (-334) PLN/yr. The sign is model-dependent: under the
  BLAST models as identified (`lab`), C1 is at +163 / -10 and C* at +499 / +404 PLN/yr (PV 1.0).
- **What perfect foresight adds over C1, net of ageing:** +391 (+267) PLN/yr, positive for every household and under
  every ageing model evaluated (+250 to +410 at PV 1.0, +100 to +280 at PV 1.5). This bounds H1: a causal controller can add at most this much.
- **Pricing ageing in the optimiser** barely changes C*'s net value under the headline model (+5 (+15) PLN/yr over
  no ageing cost); the highest wear cost (0.64 PLN/kWh) cuts battery exports from 983 to 372 kWh/yr and costs 107 (52)
  PLN/yr when the headline model is the truth.
- **Deposit:** at PV 1.5 the battery raises forfeited deposit from 105 (C0) to 426 (C1) PLN/yr, because it cuts
  energy purchases that the deposit would otherwise pay; C* exporting at evening prices forfeits 1 300-1 500 PLN/yr.
  Under net-billing the deposit takes part of the battery's value.
- **H4** (calendar share >= 0.30 under C1): 0.73 under the headline; holds for six of the seven model-scenario
  combinations evaluated and fails for `lfp_250ah` `field` (0.27). By the registered rule: model-dependent, supported
  under the headline.
- **H5** (no subsidy, 10 kWh at the central 2 000 PLN/kWh, median-load household, C1): NPV -14 375 (-13 918) PLN.
  Negative in every one of the 320 combinations of controller, ageing model, price (1 500-3 000 PLN/kWh) and subsidy
  (median over households); the best case, C* with PME2 at 1 500 PLN/kWh, is about -2 400 PLN. Supported.
- **Caveats:** German load profiles on a Polish calendar; one location; G11 2026 rates for the whole year; fixed
  charges omitted; C* knows the future; NPV has no residual value after 10 years (the battery still holds about
  82 % of its capacity under the headline model) and lets the saving fall with state of health.

## Review of 2026-12-09: what to improve (before any backtest)

Found by a literature, code and rules search after the field check. Ordered by how much each item can move the
answer. Nothing here changes the registered hypotheses; items marked *model* change the evaluation model and must be
done, or explicitly dropped, before the first backtest run.

Ageing
1. *model*, **done** (headline since the second field-check run) **Third ageing model: Naumann et al. as published.** TUM's simses (BSD-3, v2.1.1) carries the published
   coefficients of the Naumann calendar (2018, sqrt-time, temperature and SoC stress) and cycle (2020, sqrt-FEC,
   C-rate and depth stress) models. A scratch run on three HTW households under C1 at 20 C gives about 2.0 points a
   year over 8 years (calendar share 0.68-0.75) without any scalar, against 1.13 for NREL's re-identification of the
   same data. So the lab-to-field gap of the field check may be mostly a matter of which fit of the lab data is
   used. Implement as `naumann_lfp`, reproduce simses on a test path, and report it beside the BLAST models; the
   `field` scalar then becomes a sensitivity, not the headline. (https://pypi.org/project/simses/,
   https://tum-ees.github.io/simses/)
2. **LFP-only field target.** Figgener et al. measured first-generation systems and validated the method on NMC, LMO
   and LFP; the per-system chemistry is in the paper's supplement and Figgener's thesis (RWTH, ISEA vol. 177). Use
   the LFP systems' fade if they can be told apart. The Zenodo data (CC BY 4.0) also hold pack and room temperature
   at 1 s: use them for the battery temperature instead of a constant 20 C.
3. **Value of fade, not cost of capacity.** `wear_cost_per_kwh` charges capex / 20 % of fade per point, as if every
   kWh of capacity were worth its price. For a household whose battery is larger than its daily surplus, lost
   capacity is worth much less. Collath et al. (Applied Energy 348, 2023, 121531; code at
   gitlab.lrz.de/open-ees-ses/aging-aware-MPC) find that an ageing cost tuned by lifetime simulation beats one set
   from the battery price, and that a linearised calendar term adds 24.9 % lifetime profit over a
   throughput-only cost (29.3 % with linearised calendar and cycle terms; checked against the paper, 2026-12-10). Plan: tune the wear cost per household by lifetime simulation (C3/C4), and add a linear
   SoC-level penalty for calendar ageing in the LP.

Control
4. **Delayed charging as a cheap controller (C1b).** Charging toward the PV peak instead of at first surplus keeps
   the mean SoC lower and ages the battery less (Figgener et al.; HTW Berlin's "Dein Stromspeicher kann mehr"
   campaign). Under RCE it is also price-aware: in June 2026 the daily midday minimum RCE had a median of 0.09
   PLN/kWh against an evening maximum of 0.91, with 127 negative quarter-hours (PSE API, fetched 2026-12-09). A rule
   needing only a PV forecast may capture much of C3's value.
5. **Benchmark against controllers households actually run:** EMHASS (LP, HiGHS, MPC; Home Assistant) and batcontrol
   (dynamic tariffs); the Home Assistant RCE integration (ha_rce) shows next-day prices from about 15:00, so the
   information timing uses 15:00, not 14:00.
6. **Causal weather forecasts:** Open-Meteo's Single Runs API serves individual archived runs by initialisation time
   (ECMWF IFS HRES from March 2024, other models from 2026-04-02); the Historical Forecast API stitches runs and is
   not causal. C3/C4 use Single Runs.

Rules and economics
7. **PME2 subsidy (call 2026-10-20 to 2027-10-01):** the lowest of 30 % of eligible cost, 800 PLN per kWh and 16 000
   PLN (8 000 for net-metering); at least 10 kWh; battery cost at most 3 000 PLN/kWh; EMS and backup (island)
   operation required; up to 2 000 PLN more for EU-made storage. The 10 kWh floor creates a step in the NPV across
   capacity (H3, H5); backup hardware adds cost.
8. **Deposit at a change of seller (from 2027-01-17):** the old seller must pay out the unused overpayment by the end
   of the following month. If this payout is not capped at the 30 % refund share, switching seller turns the
   deposit into cash and the shadow price lambda moves toward 1. Read the amending act before the first run.
9. **Capex scenarios:** sun.store averages for September 2026, hardware only: 94 EUR/kWh (low-voltage), 154
   (high-voltage, budget), 315 (high-voltage, premium). Add installation, inverter and backup from quotes.

System losses and cost metrics (exploratory checks of 2026-12-09, results/checks/2026-12-09_losses_lcos.md)
11. *model*, **done** (`rcebattery.plant`) **Part-load and standby losses in the evaluation.** The constant 0.95/0.95 efficiencies hide the losses
    that HTW's Stromspeicher-Inspektion 2026 measures: standby 4-64 W and discharge efficiency at 100 W from 66 to
    86 %. With a Schmidt-Sauer loss curve P_loss = p0 + k1 P + k2 P^2 fitted to those figures, the battery's saving
    under C1 falls by 2 % (best device), 9 % (median) and 32 % (worst named device), median over the households, at
    15-minute resolution (a lower bound). That is the size of the controller effects H1 tests, so every result is
    reported for three device archetypes (best, median, worst), scored ex post like ageing. In the LP the fixed
    loss p0 needs a binary per step (MILP in HiGHS) or is dropped; test whether it changes decisions.
12. **LCOS as a cross-check of H5.** A one-line levelised cost reproduces the investment question before the
    backtest: at 2000 PLN/kWh installed with PME2, a 10 kWh battery costs about 1.1-1.2 PLN per kWh delivered over
    10 years, against an avoided import price of 0.96-1.10 PLN/kWh (G11 2026). The backtest's NPV must agree with
    this order of magnitude; service life (10 vs 15 years) and capex move LCOS far more than the fade rate does.
13. **Voltage-driven PV trips (not quantified).** Inverters disconnect when the 10-minute mean voltage exceeds 253 V
    (instantly above 264 V); while disconnected, the house buys from the grid. A battery that charges at the PV
    peak lowers export and so the voltage rise (roughly R P / U on a resistive LV feeder), adding value outside the
    tariff. No open voltage data for Polish feeders were found; at most a scenario, not a headline.
14. **done** (`ageing.cell_temperature`, parameters still estimated) **Battery temperature: a lumped model, not
    finite elements.** C dT/dt = P_loss - hA (T - T_room), with
    C ~ 11 kJ/K per kWh and hA ~ 8 W/K for a 10 kWh cabinet (assumed, not measured), on the C1 path of the median
    household: mean self-heating 1.4 K (3.4 K for lossy cells), which raises 10-year fade by 6 % (14 %) in
    `lfp_sony_murata` and not at all in `lfp_250ah`. A 5 K error in the room temperature moves it by -16 % / +18 %.
    So the installation site matters more than heat inside the pack, and a spatial (FEM) thermal model adds nothing
    to this question. Fit C and hA from the Figgener data (pack housing and room temperature at 1 s) and feed T(t)
    to the ageing model (`analysis/selfheat_check.py`).

Data
10. No open data set of quarter-hour loads for many Polish households was found. Lerta (4 Polish households, 6 s,
    CC BY-SA 4.0, Zenodo 5608475) can check the daily shape only; HTW stays the main load set.

## Open before the first run

- Confirm with an operator or seller whether import and export are netted per quarter-hour or per hour.
- Ask PSE about the licence of API data.
- Settle the grid-charging question with a legal source before it enters any headline result.
- Check in the act whether the refund cap applies to the export value with or without the 1.23 factor, and whether
  a month's credit can pay for energy bought in the same month.
- Battery temperature: indoor installations are taken as 20 C; a garage or outdoor case (PVGIS 2 m air temperature,
  damped) is a sensitivity still to build.
- Replacement cost per kWh for the wear cost and NPV: from the price index, once chosen.
- Whether the deposit payout at a change of seller (from 2027-01-17) is capped (item 8 of the review above).
