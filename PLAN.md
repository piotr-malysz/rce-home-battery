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
- Import tariffs: (a) fixed seller price, G11 distribution; (b) dynamic seller price (DAM-based), G12 or G12e
  distribution. 2026 distribution rates of the operator in question, VAT included.
- Hardware rule from 2026-12-01: battery power up to 2.2x the PV power without summing, provided PV plus battery
  export no more than the PV power. The export cap is a hard constraint in every controller.
- Charging from the grid to export later: excluded in the main run, because its legality is disputed; reported as
  a sensitivity.
- Subsidy scenario PME2: up to 19,000 PLN per metering point, at most 30% of eligible cost, battery of 10 kWh or more.

## Information timing

RCE is derived from the day-ahead market and published around 14:00 for the next day. At the evening decision
point, prices for the next day are therefore known. Price uncertainty enters through:
- the value of energy held over midnight into the day after (D+2 prices, not yet known);
- decisions taken before 14:00.
The larger uncertainty is in PV output and household load, which are forecast in every controller except C*.

## Data

| source | content | access | licence and handling |
|---|---|---|---|
| PSE API v2, api.raporty.pse.pl | rce-pln (RCE, from 2024-06-14 in the API), his-wlk-cal (PV, wind, demand) | free, no key | no licence found: downloaded at run time, not redistributed, vintage recorded |
| ENTSO-E Transparency (entsoe-py) | PL day-ahead prices, load and RES forecasts | free token | download at run time |
| Open-Meteo | historical weather, archived forecast runs (no look-ahead) | free, non-commercial | CC BY 4.0 |
| PVGIS (JRC) | hourly PV output by location | free | no restrictions |
| HTW Berlin load profiles | 74 single-family households, 1 s | free | cite Tjaden et al. |
| WPuQ (Schlemminger et al. 2022, Sci. Data 9, 56) | 38 houses, 10 s, with heat pumps | open | cite |
| Own CSIRE / Moje IRE export | 15-min import and export of one Polish household | private | validation only, not published |
| OSD standard profiles (IRiESD) | G11, G12 profiles | public | baseline |
| Naumann LFP data, BLAST-Lite | LFP calendar and cycle ageing | open; BSD-3 code | ageing model and its check |
| Figgener field data | home storage operation and fade | open (Zenodo) | calibration check |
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

Ageing enters the objective of C3, C4 and C* as a cycle-depth cost (piecewise linear, Xu et al.) plus a penalty
on time spent at high SoC (calendar). Variants without the ageing term are run to measure its effect.

## Ageing evaluation

All controllers are scored on the same ex-post ageing model, independent of the cost used inside the optimiser:
- rainflow counting of the full SoC path (own code, checked against the `rainflow` package, ASTM E1049);
- cycle fade per counted cycle and calendar fade per SoC and temperature dwell, from the Naumann LFP model;
- cross-check with BLAST-Lite `Lfp_Gr_250AhPrismatic`;
- replacement at 80% (sensitivity 70%) state of health.

## Hypotheses

- **H1 (value of control).** C4 earns more net value than C1 after ex-post ageing. Test: annual net value
  difference, 95% interval from a weekly block bootstrap, across the HTW households.
- **H2 (forecast type).** C4 beats C3 net of ageing (quantile over point, transferring the Polish DAM result of
  Uniejewski and Weron to a prosumer).
- **H3 (pricing ageing changes the decision).** The NPV-optimal capacity with ageing priced is smaller than without.
- **H4 (calendar ageing matters).** For C1 with LFP, calendar fade is at least 30% of total fade over 10 years.
- **H5 (economics).** Without subsidy, a 10 kWh battery at the median 2026 price has negative 10-year NPV for the
  median household under C1, and the sign under C4 is reported whatever it is.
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

## Repository layout

```
rcebattery/
    data.py         PSE, ENTSO-E, Open-Meteo, PVGIS, load profiles; download at run time, SHA-256 pins
    tariffs.py      net-billing deposit (x1.23, 12 months, refund cap), distribution and seller tariffs
    forecasts.py    PV and load forecasts, point and quantile; D+1 price forecast
    controllers.py  C0-C4 and C* (LP via HiGHS)
    ageing.py       rainflow, Naumann LFP calendar and cycle model, BLAST-Lite cross-check
    economics.py    NPV, replacement, subsidy, capex scenarios
    evaluate.py     walk-forward runs, block bootstrap
    report.py, cli.py
tests/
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

## Open before the first run

- Confirm with an operator or seller whether import and export are netted per quarter-hour or per hour.
- Ask PSE about the licence of API data.
- Settle the grid-charging question with a legal source before it enters any headline result.
- Check in the act whether the refund cap applies to the export value with or without the 1.23 factor, and whether
  a month's credit can pay for energy bought in the same month.
