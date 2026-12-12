# Does a home battery pay under Polish net-billing? Ageing, control, tariffs and cost (draft)

Dec 13, 2026 · @Piotr

## Abstract

At median 2026 prices, a 10 kWh home battery does not pay for a Polish net-billing prosumer once its ageing is priced. This holds for every controller, import tariff, operator area and subsidy tested. The backtest runs 74 household load profiles on quarter-hour market prices (RCE) from December 2025 to November 2026. PV is sized at 1.0 and 1.5 kWp per MWh of annual load, and the runs use three LFP ageing models and measured inverter losses. Hypotheses, controllers and test periods were fixed in a written plan before the data they were tested on were seen.

Self-consumption saves about 835 PLN a year on the bill, while the battery's ageing costs about 1,250 PLN a year, three quarters of it calendar ageing. A forecast-driven controller on quantile forecasts adds 239 PLN a year over self-consumption after ageing (95 % interval 70 to 480), 74 % of what perfect foresight adds; the same controller on point forecasts adds 272 (87 %). Quantile forecasts do not beat point forecasts (−36 PLN a year), and pricing calendar ageing in the plan adds only 27 PLN a year. A simple delayed-charging rule adds 181 PLN a year, because it stores the midday PV, when RCE is lowest.

Valuing capacity fade by what the lost capacity would have saved does not make the optimal battery smaller, so H3 is not supported. Without a battery, the two-zone G12 tariff is cheapest for every household in all five operator areas. With one, the best option is G12 with night-rate grid charging, which still loses 96–352 PLN a year net of ageing under the headline ageing model, depending on the operator. With a 2,000 PLN fixed cost (an existing hybrid inverter), a 10 kWh battery breaks even at 425 PLN per kWh, or 623 with the PME2 subsidy. Crediting the battery's residual value changes little.

Two outside reviews found errors in the code and inconsistencies in the method, and a second search of the sources found three settlement rules modelled wrongly: import and export are balanced per clock hour, a month's deposit is usable only from the next month, and the capacity charge falls with grid import. All were corrected in designs registered before full reruns. The conclusions held; margins moved by tens of PLN a year, and the second round raised break-even prices by about 80 PLN per kWh.

## 1. Introduction

Polish prosumers in net-billing sell surplus PV at the market price RCE, set every quarter-hour since October 2025. Midday RCE is often near zero or negative and evening RCE often above 1 PLN/kWh. A home battery promises to move energy across that gap, and subsidies (PME2) and sellers promote it.

The Polish studies of this question are case studies (Cieślak 2024; Michalski et al. 2024; Goryl 2025; Łach and Jasińska-Biliczak 2026) or NPV calculations with simple dispatch (Neugebauer et al. 2024; Wiśniewski and Pawlak 2025). Those that count costs mostly find that storage pays only when cheap and subsidised, or under fast-rising prices. None that we found prices ageing from the battery's state-of-charge path. Wiśniewski and Pawlak (2025), for example, report a positive 10-year NPV for 6 kWp with 15 kWh without subsidy, with neither capacity loss nor replacement in the cash flows. The closest work, Kazanecka et al. (2026), runs a home energy manager under a dynamic tariff on selected days of 2025 and names battery life-cycle cost as the open step.

This paper fills that gap with a backtest planned in advance. It asks four questions:

1. How much of the perfect-foresight value of a home battery does a forecast-driven controller recover, net of cycle and calendar ageing?
2. Which capacity maximises NPV under the 2026 rules, with and without the PME2 subsidy?
3. How sensitive are the answers to a narrower intra-day price spread as storage spreads?
4. Which import tariff, and which operator's area, brings a battery closest to paying?

Three features set the study apart:

- **Pricing ageing from the state-of-charge path.** Every run is aged with three published LFP models, checked against field data from home batteries.
- **Fully causal controllers.** They use archived weather forecasts and the price information available at decision time.
- **Pre-registration.** Every hypothesis, controller revision and test period was written down and committed before the data it was tested on were seen.

Section 2 sets out the settlement rules and 2026 prices, Section 3 the data, models and controllers, and Section 4 the registered hypotheses and the order of work. Sections 5 to 10 report the results: ageing and the value of a battery, control, capacity, a narrower price spread, import tariffs and operators, and cost. Section 11 sets them against the literature, and Section 12 concludes.

## 2. Rules and prices

The deposit, not cash, is what a prosumer earns, and it pays for energy only. The settlement modelled follows the rules in force in December 2026:

- Each exported kWh credits RCE × 1.23 to a prosumer deposit; a negative RCE credits nothing.
- A month's credit is assigned to the account in the next month and pays for purchased energy for 12 months from then, oldest first. It never pays for distribution or fixed charges.
- After that the unused rest is refunded up to 30 % of that month's export value before the 1.23 factor (RES act, art. 4(11a)), by the end of the 13th month after the export month, and the rest is forfeited.
- From 1 December 2026 a battery may have up to 2.2 times the PV power without its power being added to the installation's, provided PV and battery together export no more than the PV power (Dz.U. 2026 poz. 1347). Both limits bind every run: the battery's power is capped at 2.2 times the PV power, and exports at the PV power.
- Charging from the grid in order to export later is excluded; lawyers' readings hold that grid energy in the battery is for the household's own use only. Charging from the grid to serve the house later is allowed, and the controller that does it never exports from the battery.
- Import and export are balanced over each clock hour on all phases, as the sellers' net-billing terms specify, although RCE changes every quarter-hour. The hour's net export is split equally over its four quarter-hours and each part is valued at that quarter's RCE, so a kWh exported in any quarter of a net-export hour is worth the hour's mean of max(RCE, 0); the planners use that hourly value.

A marginal PLN of deposit is therefore worth 1 PLN when the household's purchases use it, but only 0.30 / 1.23 = 0.24 PLN when the month's credit overflows the refund cap. Every optimiser values exports at this monthly marginal value, read from a settled ledger. The forecast-driven controllers take it from self-consumption's ledger on the year before the scored one, so they use no information from the scored year; perfect foresight iterates on its own ledger.

Import tariffs, 2026, gross (VAT 23 %, excise in the energy price), means over the four default sellers and five largest operators:

| Tariff | Energy, PLN/kWh | Distribution, PLN/kWh | Total, PLN/kWh |
| --- | --- | --- | --- |
| G11 | 0.62 | 0.40 | 1.02 |
| G12, day (6–13, 15–22) | 0.7027 | 0.4476 | 1.150 |
| G12, night (13–15, 22–6) | 0.4665 | 0.1425 | 0.609 |
| Dynamic | (hourly day-ahead price + 0.087) × 1.23 | G12 rates | varies |

The dynamic formula is Enea's published 2026 price list, one offer among several. It is billed on the hourly mean of quarter-hour RCE, which is set on the TGE day-ahead market, and the planner prices imports the same way; RCE was not checked against the TGE or ENTSO-E series. The main runs use these mean rates and the 13–15 and 22–6 layout. Section 9 repeats the comparison with each operator's own rates and zones, including PGE's summer afternoon hours of 15–17. Fixed monthly charges are left out, except the capacity charge: it is a monthly flat rate, but its tier is set by the year's energy taken from the grid (2026, net: 4.29 PLN below 500 kWh, 10.31 for 500–1,200, 17.18 above 1,200 to 2,800 and 24.05 above 2,800, plus VAT), so a battery that cuts imports can move a household down a tier, worth about 101 PLN a year.

The PME2 subsidy pays a net-billing prosumer the lowest of 30 % of eligible cost, 800 PLN per kWh and 16,000 PLN, for a battery of at least 10 kWh and at least 2 kWh per kWp of PV, with an energy manager and backup operation. The 19,000 PLN often quoted is the most per metering point, with a heat store and a hybrid inverter; neither is modelled. The 2 kWh per kWp rule rules out 10 kWh for 26 of the 74 households at PV 1.0 and for 61 at PV 1.5.

## 3. Data and methods

Each household is simulated at quarter-hour resolution for 14 months and scored on the last 12, with ageing priced ex post. The ingredients:

- **Loads:** the 74 HTW Berlin household profiles (1-minute data, 2010), mapped onto the Polish calendar by weekday and day of year at local clock time. The HTW profiles are not redistributed; only aggregates are published.
- **PV:** modelled, not measured: Open-Meteo archive plane-of-array irradiance for Warsaw (35°, south), hourly and held flat over its four quarter-hours, through a NOCT model scaled to PVGIS. The "actual" PV the forecasts are scored against is this model, so forecast errors are model against model and quarter-hour variability is missing. PV is sized at 1.0 and 1.5 kWp per MWh of annual load.
- **Prices:** quarter-hour RCE from the PSE API. The test period runs from October 2025 to November 2026, scored from December 2025. Mean RCE was 0.569 PLN/kWh, 3.8 % of quarter-hours were negative, and the median daily evening-maximum minus midday-minimum spread was 0.69 PLN/kWh.
- **Development period:** August 2024 to September 2025, with hourly RCE. Every controller revision was chosen there, never on the test period.
- **Forecasts:** archived Open-Meteo forecast runs (Previous Runs API). Each hour takes the shortest lead whose run was out by decision time, counting a run as out 7 hours after its start, with a 30-day bias correction. Load is the mean of the previous seven days. Prices are known for today, for tomorrow from 15:00, and by persistence before that.
- **Plant:** a 10 kWh / 5 kW LFP battery (power capped at 2.2 times the PV power), 5–100 % state of charge. Plans assume 95 % efficiency each way. Execution runs on three inverter archetypes from HTW's Stromspeicher-Inspektion 2026 (standby 4, 15 and 64 W, with part-load losses); results use the median one.
- **Ageing:** the Naumann et al. LFP model as published (headline) and two NREL BLAST-Lite LFP models, each with lab, pack and field-fitted scalars. Cell temperature is 20 °C plus self-heating from a lumped thermal model. Ageing cost per year = replacement cost × fade / 20 %.
- **Settlement:** the scored year's meter flows, balanced per clock hour, are repeated for three calendar years and the third year's cash is the bill. Deposit lots are thus used, refunded or forfeited by the rules, and no open balance needs a value.

The controllers, from no battery to perfect foresight:

| Controller | Information | Decision |
| --- | --- | --- |
| C0 | – | No battery |
| C1 | Present only | Charge from surplus, discharge into deficit (self-consumption) |
| C1d | PV forecast, load profile | C1, but PV charges the battery only once 0.8 × the forecast surplus left in the day no longer exceeds the room in it |
| C2 | Present prices | C1, plus battery export 16–22 h when its value beats the import price |
| C3 | Archived forecasts | Hourly LP over today and tomorrow, executed in modes on the device |
| C3b | Archived forecasts | C3, with battery export only where its value reaches the import price |
| C4 | Forecast quantiles | C3b planned on PV at its 25 % and load at its 75 % quantile |
| C5 | Archived forecasts | C3b with the calendar ageing cost of stored energy in the LP |
| C3b-g | Archived forecasts | C3b with grid charging allowed and battery export forbidden |
| C\* | Perfect foresight | Daily LP with the headline wear cost, deposit values iterated, the plan with the lowest bill plus ageing of up to five kept |

### Model equations

The equations below are those the code runs. Each was checked against its implementation and, for the ageing model, against the published coefficients.

The deposit credit and refund cap of month m:

```latex
D_m = 1.23 \sum_{h \in m} \frac{E^{\mathrm{exp}}_h}{4} \sum_{q \in h} \max(\mathrm{RCE}_q, 0), \qquad R_m = \frac{0.30}{1.23} D_m, \qquad E^{\mathrm{exp}}_h = \max\Big(\sum_{q \in h} (E^{\mathrm{out}}_q - E^{\mathrm{in}}_q), 0\Big)
```

The marginal deposit value λ\_m is 1 when month m's lot is used or refunded in full, and 0.30 / 1.23 = 0.24 when it overflows. Each planning window solves a linear programme, with import price p\_t and battery energy e\_t:

```latex
\min \sum_t \Big[ p_t \big(E^{\mathrm{imp}}_t + E^{\mathrm{gch}}_t\big) - 1.23\,\lambda_m \max(\mathrm{RCE}_t,0)\big(E^{\mathrm{pv,exp}}_t + E^{\mathrm{dis,exp}}_t\big) + w\big(E^{\mathrm{dis,load}}_t + E^{\mathrm{dis,exp}}_t\big) \Big]
```

```latex
e_t = e_{t-1} + \eta_c \big(E^{\mathrm{pv,ch}}_t + E^{\mathrm{gch}}_t\big) - \frac{E^{\mathrm{dis,load}}_t + E^{\mathrm{dis,exp}}_t}{\eta_d}, \qquad e_{\min} \le e_t \le e_{\max}
```

The programme also enforces the PV split, the house balance and the power limits. Exports stay within the PV power, and PV and battery serve the house first: d\_t × E^dis,exp ≤ (PΔt − d\_t) × E^dis,load, where d\_t is the house deficit capped at the battery's PΔt. The wear cost prices cycle ageing only; calendar ageing enters the objective only in C5 (below).

```latex
w = \varepsilon\,\frac{c_{\mathrm{repl}}\; \bar q_{\mathrm{EFC}}}{0.2\; \eta_d} = 0.51 \times \frac{1400 \times 2.55\cdot 10^{-5}}{0.2 \times 0.95} = 0.096\ \mathrm{PLN/kWh}
```

Here c\_repl = 1,400 PLN/kWh (70 % of 2,000), q̄\_EFC is the average fade per equivalent full cycle over ten years in the field check, and ε is the elasticity of ten-year cycle loss to throughput: 0.51 for the square-root law of Naumann et al., 0.84 for BLAST-Lite lfp\_250ah. A planner that cycles a little more every day adds ε times the average cost per cycle, so w is the marginal wear cost. C3b exports from the battery only where 1.23 λ\_m RCE\_t ≥ p\_t: the discharge wear is paid whether the kWh goes to the grid now or to the house later.

The Naumann et al. capacity loss, per unit, with T in kelvin, t in seconds and FEC in full equivalent cycles (cell Sony/Murata US26650FTC1):

```latex
Q_{\mathrm{cal}} = k_{\mathrm{ref}}\, e^{-\frac{E_a}{R}\left(\frac{1}{T}-\frac{1}{298.15}\right)} \left[2.8575\,(\mathrm{SoC}-0.5)^3 + 0.60225\right] \sqrt{t}, \qquad k_{\mathrm{ref}} = 1.2571\cdot 10^{-5}\ \mathrm{s^{-1/2}},\quad E_a = 17\,126\ \mathrm{J/mol}
```

```latex
Q_{\mathrm{cyc}} = \frac{1}{100}\,\big(0.0630\,C + 0.0971\big)\left[4.0253\,(\mathrm{DoD}-0.6)^3 + 1.0923\right] \sqrt{\mathrm{FEC}}
```

Under changing stress each part grows as the square root of the summed squared stress times time (or FEC), as in TUM's SimSES. The C-rate is capped at 1, the range of the cycle tests.

C5 adds a cost of holding energy to the LP. It is the calendar part above, linearised over a 10-year life with the one-year path repeated:

```latex
c^{\mathrm{cal}}_t = A\,\breve g\!\left(\frac{e_t}{K}\right),\qquad A = \frac{K\,c_{\mathrm{repl}}}{0.2}\,\frac{k_T\,\Delta t}{2\sqrt{L\,g(0.37)}},\qquad g(s) = k_{\mathrm{SoC}}(s)^2
```

Here ğ is the lower convex envelope of g on SoC 0.05–1 (the LP needs a convex cost), k\_T is the calendar rate at 20 °C, L = 10 years, Δt is one quarter-hour and 0.37 is C3b's mean state of charge on the development year. For 10 kWh, A = 0.0332 PLN per step, so holding 1 kWh for a day costs 0.14 PLN below 70 % SoC and 1.12 PLN above 95 %. The linearisation matches the change in scored ageing to within 1 %.

Cell temperature, inverter discharge losses (Schmidt–Sauer form) and PV output:

```latex
C\,\frac{dT}{dt} = P_{\mathrm{loss}} - hA\,(T - T_{\mathrm{room}}), \qquad C = 11\ \mathrm{kJ/K\ per\ kWh},\quad hA = 8\ \mathrm{W/K} \times (K/10)^{2/3},\quad T_{\mathrm{room}} = 20\,^{\circ}\mathrm{C}
```

```latex
P_{\mathrm{loss}} = p_0 + k_1 P + k_2 P^2, \qquad k_1 = 0.0109,\quad k_2 = 6.95\cdot 10^{-7}\ \mathrm{W^{-1}},\quad p_0 = 15,\ 30,\ 50\ \mathrm{W}
```

```latex
P = s\,\frac{G}{1000}\big[1 + \gamma\,(T_{\mathrm{cell}} - 25)\big](1 - L), \qquad T_{\mathrm{cell}} = T_{\mathrm{air}} + \frac{G\,(\mathrm{NOCT}-20)}{800}
```

Cell losses heating the pack are 2.5 % of the power through the cells. The PV parameters are γ = −0.0035 per K, NOCT = 45 °C, L = 0.14 and s = 0.980, fitted to PVGIS; air temperature per hour is the mean of the hour's start and end values.

The yearly ageing cost (the net value of H1 and H2), and the NPV of capacity K with a fixed and a per-kWh cost:

```latex
A = c_{\mathrm{repl}}\, K\, \frac{\Delta Q_{\mathrm{year}}}{0.2}, \qquad \mathrm{NPV}(K) = -(F + vK) + S_{\mathrm{PME2}} + \sum_{y=1}^{N} \frac{S\big(K\,\mathrm{SoH}_{y-1/2}\big)}{(1+r)^y} - \sum_{y \in \mathcal{R}} \frac{vK\,(1-g)^y}{(1+r)^y}
```

S(·) is the household's own saving curve, ℛ is the set of replacement years below 80 % state of health, and S\_PME2 = min(0.3 (F + vK), 800 K, 16,000) for K ≥ 10 kWh and K ≥ 2 kWh per kWp. Horizons past 10 years also credit the residual value below, so that a battery replaced late is not charged in full. The ageing cost A is an annual charge; it is never added to an NPV that already pays the capex.

The residual-value sensitivity (Section 10) adds the life left above 80 % state of health at the horizon N, at the replacement price p\_repl per kWh and discounted:

```latex
R = \frac{p_{\mathrm{repl}}\, K\, \max\!\big(\mathrm{SoH}_N - 0.8,\ 0\big)}{0.2\,(1+r)^N}
```

## 4. Pre-registration and test protocol

The plan fixing hypotheses, controllers, periods and the evaluation was committed before any data were downloaded. From the capacity sweep on, every design was committed before its run. Earlier, the designs of stage 2, C3b and C4 were committed together with their results, and one design review used June 2026 RCE, which lies in the test period. An outside review in December 2026 found errors in the code and inconsistencies in the method; the corrections were registered before any rerun, and every result below comes from the corrected pipeline. The earlier numbers are set against the new ones in the repository.

The registered hypotheses:

- **H1 (value of control):** C4 earns more net value than C1 after ageing.
- **H2 (forecast type):** C4 beats C3 net of ageing, i.e. quantile forecasts beat point forecasts, as Uniejewski and Weron found for bidding on the Polish day-ahead market.
- **H3 (pricing ageing changes the decision):** the NPV-optimal capacity with ageing priced is smaller than without.
- **H4 (calendar ageing matters):** under C1, calendar fade is at least 30 % of total fade over 10 years.
- **H5 (economics):** without subsidy, a 10 kWh battery at the median 2026 price has a negative 10-year NPV for the median household under C1.
- **H6 (pricing calendar ageing in the plan), added before its run:** C5, which is C3b with the calendar cost of stored energy in its LP, earns more net value than C3b.

A null result was to be reported as a result. A conclusion whose sign changes across ageing models is reported as model-dependent.

The work ran in this order:

1. Field check of the ageing models against home batteries in the field, before any hypothesis.
2. Stage 1 (C0, C1, C\*) and stage 2 (C2, C3) on the test period.
3. C3 revised into C3b on the development period by a selection rule fixed beforehand, then scored once on the test period.
4. C4 developed on the development period by a registered rule, then scored once (H1, H2).
5. Capacity sweep (H3), spread compression, import tariffs and cost scenarios, each registered before its run.
6. C5 (H6) and the delayed-charging rule C1d developed on the development period, then scored once; C1d then run through the capacity, tariff and cost analyses.
7. The NPV with residual value, and G11 and G12 per operator, each registered before its run.
8. After an outside review, the corrections registered before any rerun, then every result above rerun once.
9. After a second review and a second search of the sources, the second corrections registered before any rerun (one item, the capacity charge, added during a first start that was then stopped and restarted from the beginning), then every result rerun once more. The numbers in this draft are from that rerun.

The forecast-driven controllers run on a stratified sample of 25 households (every third by annual load), for compute. H1, H2 and H6 use a weekly block bootstrap: 53 one-week blocks, drawn within their season and jointly for all households, 2,000 replicates. Each household's resampled weekly bill difference is re-centred on its exact steady-state difference, the ageing difference is held at its yearly value, and the interval is that of the median over households. It answers how much a different year's weeks would move the result. The narrower interval from resampling households answers only how much the choice of households would.

## 5. Results: ageing and the value of a battery

A 10 kWh battery under self-consumption saves about 835 PLN a year but ages by about 1,250 PLN a year. Its net value is therefore negative, and 73 % of that ageing is calendar ageing, paid whether the battery works or not.

**Field check.** Under C1, the median household runs 234 equivalent full cycles a year (range 158–256), as home batteries do in the field. The Naumann et al. model as published loses 2.09 points of capacity a year over 8 years. That sits inside the 2–3 points Figgener et al. (2024) measured on 21 German home batteries. The BLAST-Lite models lose about 1 point and need a fitted factor of about 3.5, so Naumann is the headline. Inverter standby and part-load losses take 2–32 % of the battery's saving, depending on the device.

Medians over 74 households, PLN a year, PV 1.0 \[1.5\] kWp per MWh, headline ageing:

| Measure | C1 (self-consumption) | C\* (perfect foresight) |
| --- | --- | --- |
| Bill saving against no battery | 836 \[872\] | 1,242 \[1,132\] |
| Net value after ageing | −430 \[−470\] | −26 \[−214\] |
| Gain over C1, net of ageing | – | +388 \[+260\] |

Perfect foresight adds 388 \[260\] PLN a year over self-consumption net of ageing, for every household under the headline model (+238 to +421 across the seven ageing combinations at PV 1.0). It is a benchmark, not a bound on what a causal controller can add: it plans on one deposit value per month and loses 564 \[1,450\] PLN a year of deposit to the refund cap, and with half the price spread at PV 1.5 a causal controller beats it (Section 8). Under the BLAST models with lab scalars, the sign of the net value flips (C1 +256, C\* +590 at PV 1.0 for lfp\_250ah), so the level is model-dependent; the ordering is not.

The deposit takes part of the battery's value. At PV 1.5, the battery raises forfeited deposit from 81 to 443 PLN a year, because it cuts the purchases the deposit would otherwise pay for.

**H4 is supported under the headline but model-dependent.** The calendar share is 0.73, and it reaches 0.30 under six of seven model combinations; it fails for lfp\_250ah with the field scalar (0.27).

**H5 is supported.** At the central 2,000 PLN/kWh, 10 kWh under C1 has a 10-year NPV of −14,019 \[−13,797\] PLN. The median is negative in all 352 combinations of controller, device, ageing model, price (1,500–3,000 PLN/kWh) and subsidy, and no household gains in any of them. The best median, perfect foresight with PME2 at 1,500 PLN/kWh, is about −4,550 PLN.

## 6. Results: forecast-driven control (H1, H2, H6)

A forecast-driven controller recovers 87 % of what perfect foresight adds at PV 1.0 kWp per MWh, once it stops selling stored energy below the price the house later pays. With larger PV, the causal controllers gain much less than foresight, because exports land in months whose deposit already overflows.

&#91;embedded content: results/c3b\_test, results/c4\_test, results/c5\_test, results/spread · 25-household test sample, December 2025 to November 2026\]

**The registered C3 sold too much on the development period**, where it lost money against self-consumption. A rule fixed beforehand chose the fix there: export from the battery only when its value beats the import price. As first registered, the floor added the wear cost (1.21 PLN/kWh); the corrections dropped it, because the discharge wear is paid whether the kWh goes to the grid now or to the house later. That controller, C3b, was scored once on the test period. It beats self-consumption by 272 \[124\] PLN a year after ageing, for every household and under every ageing model; the registered C3, without the floor, gains 252 \[119\]. Part of the gain is slower calendar ageing, because it charges later.

**A reserve rule, found by the second review, held C3b back.** The executor held back, for every battery export planned to the end of tomorrow, energy that the plan would only charge later, so on many nights the battery did not serve the house. The first corrected run blamed C3b's lower gain on its deposit values; that explanation is withdrawn. Holding back only the exports planned before the next charge adds about 80 PLN a year, and the capacity charge takes about as much back: C3b exports 897 kWh a year from the battery and imports 1,875 kWh from the grid, against 1,187 under self-consumption, so it sits in a higher tier more often. It forfeits 485 PLN of deposit at PV 1.0.

**H1 is supported at PV 1.0 only.** C4 earns +239 PLN a year over C1 after ageing (95 % interval 70 to 480) at PV 1.0. At PV 1.5 it earns +86, but the interval, −69 to 257, includes zero. It beats self-consumption for all 25 households at both sizings.

**H2 is not supported.** C4 no longer beats the registered C3 (−24 \[−32\] PLN a year, 95 % interval −60 to 11 at PV 1.0). Against C3b, the same controller on point forecasts, C4 loses 36 \[39\] PLN a year (95 % interval −49 to −19), and it loses for every household. Its guard bands keep the battery fuller (mean state of charge 0.35 against 0.31), which costs about 27 PLN a year in ageing. The development period had already shown the point forecast ahead of every quantile variant.

**H6 is supported, but the gain is small.** C5 beats C3b by 27 PLN a year (95 % interval 14 to 42) at PV 1.0 and by 31 (18 to 42) at PV 1.5. Its bill is about the same (+4 \[−3\] PLN) and it saves about 30 on ageing, as the mean state of charge falls from 0.31 to 0.28. The sign holds under all seven ageing combinations, though under lfp\_250ah with the lab scalar the gain is only 10 PLN. C3b already charges late, so pricing what it does by accident adds little.

**A delayed-charging rule earns half or more of what control adds.** C1d is plain self-consumption that waits to charge until the forecast PV left in the day only just fills the battery. It beats C1 by 181 PLN a year (159 to 204) at PV 1.0 and by 159 (65 to 205) at PV 1.5, for every household under the headline model and for at least 88 % under every other. Of that gain, about 70 \[26\] PLN is on the bill and 104 \[150\] PLN is slower ageing. Against the prior expectation, it exports the morning PV, when RCE is still higher, and stores the midday PV, when RCE is lowest. It recovers 46 % \[58 %\] of what perfect foresight adds, without ever exporting from the battery.

## 7. Results: capacity and H3

Pricing ageing does not make the optimal battery smaller: H3 is not supported at either sizing. Ageing lowers the price at which a battery pays, but once it pays, the household should often buy as much or more.

The sweep runs C1 on all 74 households and C3b on the test sample at 0 to 20 kWh (0.5C), with fade paths over 15 years. The primary valuation charges fade by what the lost capacity would have saved: year y earns the saving of the battery's faded capacity, read from the household's own saving curve.

&#91;embedded content: results/h3 · C1 on 74 households, C3b on 25, December 2025 to November 2026\]

Because saving flattens, a large battery loses little when it fades, and a margin of capacity is worth buying when batteries are cheap. Near the break-even price, fade erases the thin margin and the best capacity drops to zero.

Households whose best capacity K\* moves when fade is valued, C1, by battery price (registered count; 74 households):

| Battery price, PLN/kWh | PV | Median K\* without fade, kWh | Median K\* with fade, kWh | Moves down | Moves up |
| --- | --- | --- | --- | --- | --- |
| 250 | 1.0 | 10 | 10 | 0 | 26 |
| 500 | 1.0 | 7.5 | 7.5 | 6 | 7 |
| 750 | 1.0 | 5 | 0 | 45 | 0 |
| 250 | 1.5 | 7.5 | 10 | 2 | 43 |
| 500 | 1.5 | 5 | 7.5 | 6 | 12 |
| 750 | 1.5 | 5 | 5 | 11 | 2 |

The conventional valuation points the other way. Scaling the saving by state of health supports H3 at both sizings, because it values a lost kWh at the average saving per kWh rather than the marginal one. A cost-of-capacity valuation also supports H3, but as built it charges the capital twice and is not used.

Under self-consumption no capacity pays at 1,500–3,000 PLN/kWh, for any household or valuation, with or without PME2. Under C3b one of the 25 households has a capacity that just pays at 1,500 PLN/kWh at PV 1.5 with fade valued. The median break-even price with fade valued is 680 \[910\] PLN/kWh under C1 and 1,100 \[1,140\] under C3b. With PME2 it rises to 810 under C1 at PV 1.0 but not at PV 1.5, where the rule of 2 kWh per kWp excludes most households from the subsidy below 15 kWh. Small batteries also carry the inverter's fixed standby: about 88 kWh a year at 2.5 kWh.

**Delayed charging moves the break-even only a little.** C1d was run through the same sweep on all 74 households, after a design registered beforehand. Its net gain over C1 grows with capacity: +83 PLN a year at 2.5 kWh, +189 at 10 and +240 at 20 (PV 1.0). Yet the median break-even rises only from 680 to 740 PLN/kWh at PV 1.0 (890 with PME2), and at PV 1.5 it falls from 910 to 855. The 10-year NPV credits no residual value, and no battery is replaced within 10 years. Slower ageing therefore counts only through the capacity left, about 1.5 points more after 10 years, worth under 15 PLN a year, while the net-value metric prices it at replacement cost. In the NPV, only C1d's bill gain remains (+76 PLN a year at 10 kWh, PV 1.0). At PV 1.5 that gain is negative for small batteries, which set the break-even there. Across tariffs C1d gains everywhere but is never the best option: G12 with grid charging stays best for every household.

## 8. Results: a narrower price spread

If storage halves the intra-day RCE spread, the forecast-driven controller's gain over self-consumption falls from 272 to 68 PLN a year. The conclusion that no battery pays only gets firmer.

Each day's quarter-hour prices are scaled about the daily mean, RCE' = daily mean + f × (RCE − daily mean), with f = 0.75 and 0.50. The daily mean stays; at f = 0.50 the median daily max-minus-min falls from 0.72 to 0.36 PLN/kWh and negative quarter-hours from 3.4 % to 0.6 %. C1, C3b and C\* run on the test sample; the import tariff is unchanged.

Medians over 25 households, 10 kWh, PLN a year (break-even: PLN per kWh, fade valued, capacities up to 10 kWh):

| Measure | PV | Spread 100 % | 75 % | 50 % |
| --- | --- | --- | --- | --- |
| C3b − C1, net of ageing | 1.0 | +272 | +155 | +68 |
| C\* − C1, net of ageing | 1.0 | +390 | +250 | +134 |
| C1 bill saving | 1.0 | 840 | 752 | 747 |
| Break-even, C3b | 1.0 | 1,100 | 810 | 520 |
| Break-even, C1 | 1.0 | 680 | 610 | 650 |
| C3b − C1, net of ageing | 1.5 | +124 | +150 | +213 |
| C\* − C1, net of ageing | 1.5 | +264 | +222 | +191 |

- **The value of control falls with the spread at PV 1.0,** in step with perfect foresight's; C3b keeps 74–87 % of it. At half the spread, C3b's bill saving (636) is below C1's (747), and its whole lead is slower calendar ageing.
- **At PV 1.5 a narrower spread helps the causal controller.** It exports less from the battery (205 instead of 583 kWh a year) and so forfeits less deposit; at half the spread it gains more than perfect foresight, which loses value to the deposit cap.
- **Self-consumption loses too.** A higher midday price makes the kWh stored instead of exported worth less. At half the spread the no-battery household's credit starts to exceed what its purchases use, which props C1 up.
- **With half the spread, forecast-driven control no longer raises the price a battery can bear** above plain self-consumption (520 against 650 PLN/kWh at PV 1.0).

## 9. Results: import tariffs and operators

Without a battery, G12 is the cheapest 2026 tariff for every one of the 25 households, 225 \[321\] PLN a year below G11. With a battery, the best option is G12 with grid charging at the night rate or, for 40 % of households at PV 1.0, C3b on G12, and it still loses 204 \[363\] PLN a year once ageing is priced.

A battery's own value is measured here against the household's cheapest tariff without a battery, because switching tariff costs nothing. Medians over 25 households, 10 kWh, PLN a year, PV 1.0 \[1.5\]:

| Measure | G11 | G12 | Dynamic |
| --- | --- | --- | --- |
| Bill without a battery | 1,672 \[1,272\] | 1,447 \[951\] | 2,411 \[1,295\] |
| Best causal controller | C3b | C3b-g | C3b-g |
| Its gain against the cheapest no-battery tariff | 719 \[553\] | 905 \[806\] | 689 \[747\] |
| The same, net of ageing | −421 \[−625\] | −239 \[−363\] | −533 \[−522\] |
| Break-even of 10 kWh, PLN/kWh (with PME2) | 490 (660) | 620 (820) | 470 (600) |

These break-evens use capex proportional to capacity and no fixed cost, as the capacity sweep does; Section 10 adds the fixed cost.

- **G12 suits a PV household without a battery.** It buys mostly in the evening and at night, and from 22:00 it pays 0.609 instead of 1.02 PLN/kWh.
- **The dynamic tariff is the dearest.** Imports fall in high-price hours: in two households checked, the import-weighted day-ahead price was 0.67–0.69 PLN/kWh against a yearly mean of 0.57. The 2026 regulated energy price, 0.495 PLN/kWh net, sits below the market.
- **Grid charging and battery export run close under G12.** C3b-g charges about 876 \[675\] kWh a year from the grid at the night rate and serves the day zone. It is the best option for 60 % of households at PV 1.0, C3b on G12 for the rest, and C3b-g for every household at PV 1.5.
- **Against G11 as the status quo, a battery looks better than it is.** Part of what it seems to earn is the tariff switch, which needs no battery.
- **Under the dynamic tariff, C3b does not export from the battery.** Its floor, the step's import price, nearly always exceeds the export value. Perfect foresight, with no such floor, exports about 1,100 kWh a year.

**Per operator.** In a run registered beforehand, each of the five operators got its own 2026 network rates, its incumbent seller's prices and its own G12 zones. The result held everywhere: G12 is the cheapest tariff without a battery for every household, and G12 with grid charging is the best of the battery options compared there for every household in every area (C3b on G12 was not among them). The operator matters more than the zone layout.

| operator | G12 saves vs G11 | net gain of C3b-g on G12 | break-even of 10 kWh, PLN/kWh (with PME2) |
| --- | --- | --- | --- |
| PGE | 290 \[301\] | −96 \[−235\] | 710 (950) |
| Energa | 276 \[290\] | −111 \[−266\] | 700 (940) |
| Stoen | 225 \[240\] | −352 \[−473\] | 540 (710) |
| Tauron | 196 \[207\] | −301 \[−429\] | 580 (750) |
| Enea | 190 \[191\] | −312 \[−471\] | 570 (770) |

In the PGE and Energa areas the G12 day price is highest, 1.25 PLN/kWh in total against 1.03–1.11 elsewhere, and so is the day–night spread that grid charging earns. PGE's summer afternoon hours (15–17 instead of 13–15) change almost nothing. The operator tariffs keep meter clocks on winter time unless the meter switches itself. On that basis the summer zones run an hour later on the local clock, which raises the bill without a battery by 72 PLN a year and improves the battery's net gain by 68.

## 10. Results: cost scenarios

The fixed part of the installed cost decides. If a hybrid inverter has to be bought, 10 kWh does not pay at any battery price without PME2; at median and high 2026 prices nothing pays at all.

Installed cost is F + v × K (gross PLN), from 2026 Polish retail prices:

- **Low:** F = 2,000 and v = 700 per kWh. A budget battery added to PV that already has a hybrid inverter with backup, so only the installation is fixed.
- **Median:** F = 8,000 (hybrid inverter plus installation) and v = 1,400.
- **High:** F = 8,000 and v = 2,400.

For 10 kWh that is 9,000, 22,000 and 32,000 PLN. Central finance is 5 % real over 10 years, with the battery replaced below 80 % state of health at a price falling 3 % a year.

Median NPV of 10 kWh against the cheapest no-battery tariff, PLN (share of households with a positive NPV), PV 1.0:

| Option | Low | Low + PME2 | Median + PME2 | High + PME2 |
| --- | --- | --- | --- | --- |
| C1 on G11 | −5,390 (0 %) | −3,226 (0 %) | −12,326 (0 %) | −20,926 (0 %) |
| C3b on G11 | −4,023 (0 %) | −1,801 (8 %) | −11,127 (0 %) | −19,727 (0 %) |
| C3b-g on G12 | −2,750 (12 %) | −766 (20 %) | −10,293 (0 %) | −19,253 (0 %) |

The PME2 columns pay the subsidy only where 10 kWh is at least 2 kWh per kWp of PV, which excludes 9 of the 25 households at PV 1.0 and 21 at PV 1.5.

- **Break-even battery prices.** With F = 2,000, the best option breaks even at a battery price of 425 PLN/kWh, or 623 with PME2. With F = 8,000 it never breaks even without PME2, and with PME2 only at about 23 PLN/kWh. The low scenario's 700 PLN/kWh lies just above that edge: the median household loses about 770 PLN over ten years and a fifth of households gain.
- **H5 holds under the new cost model.** C1 on G11 at median cost without subsidy has a median NPV of −15,988 \[−15,496\] PLN.
- **Cheaper ageing changes little.** Re-planning with the low scenario's wear cost (0.048 instead of 0.096 PLN/kWh) moves the break-even price by under 10 PLN/kWh. The G12 spread of 0.54 PLN/kWh dwarfs either wear cost.
- **Finance changes little within 10 years.** The discount rate (3–8 %) moves NPV by under 1,000 PLN. No battery falls below 80 % within 10 years, so the replacement threshold and price decline do not matter. Over 15 years, with the replacement battery's remaining life credited, C3b-g at median cost improves from −15,750 to −13,840 PLN. A residual value at year 10 adds 800–1,150 PLN.

**Crediting residual value changes little.** A sensitivity registered before the calculation credits the life left above 80 % state of health at year 10, linearly at the replacement price and discounted. Median break-even prices then rise by 0–65 PLN/kWh without PME2: C1 to 700 \[910\], C1d to 805 \[920\], C3b to 1,130 \[1,150\]. After 10 years a battery has little life left above the threshold, and small batteries under C1 have none. The best 10 kWh option (C3b-g on G12, low cost, PME2) goes from −766 to −142 PLN, positive for 48 % of households, and its break-even battery price with a 2,000 PLN fixed cost rises from 623 to 677 PLN/kWh. At median and high cost nothing pays, and H5 holds.

## 11. Discussion

The battery's problem is not its control but its calendar ageing and its fixed cost. Calendar ageing costs about 900 PLN a year at 10 kWh whether the battery works or not, and even perfect foresight adds only about 400 PLN a year.

Ranked by size, the levers for 10 kWh at PV 1.0 are these, with upfront sums spread over ten years at 5 %. First comes what the household pays upfront: buying a hybrid inverter or not (about 780 PLN a year) and a battery at 1,400 rather than 700 PLN/kWh (about 910). Next come the subsidy (up to 850 PLN a year, where the battery qualifies) and control (180–270). The tariff and the operator's area add about 200 PLN a year each. Last comes pricing calendar ageing in the plan (about 30).

**For households,** the order of steps matters:

1. Switch a PV household to G12; it saves 190–290 PLN a year, depending on the operator, with no investment.
2. Consider a battery only where PV already runs on a hybrid inverter with backup, the battery costs well under 1,000 PLN/kWh, and PME2 applies, which needs at least 2 kWh of battery per kWp of PV. The case is strongest in the PGE and Energa areas.
3. Run it with an export floor or night-rate grid charging, not plain self-consumption. Where the inverter offers only rules, forecast-based delayed charging still adds about 180 PLN a year.

**For policy,** four features of the rules shape the result:

- The deposit absorbs part of a battery's value: once a month's credit overflows the refund cap, an extra PLN of export is worth 0.24.
- PME2 decides the sign at the margin, but only for cheap batteries, and its rule of 2 kWh per kWp asks larger PV systems for larger batteries than pay.
- A regulated tariff below the market price makes the dynamic tariff the dearest choice for a PV household, which blunts the price signal storage is meant to answer.
- In four of the five operator areas, network rates set most of the G12 day–night spread, so the distribution tariff decides more than the energy price where a battery comes closest to paying. Meter clocks kept on winter time also move the summer zones an hour later than the tariff tables suggest.

**Against the literature,** the model's inputs agree with measured benchmarks, while the economic results differ from earlier studies for identifiable reasons:

| Study | Setting | Reported there | This study |
| --- | --- | --- | --- |
| [Figgener et al. 2024](https://doi.org/10.1038/s41560-024-01620-9) | 21 German home batteries, up to 8 years | 2–3 points of capacity lost a year | Naumann model under C1: 2.09 points a year |
| [Mirletz and Laws 2023](https://docs.nrel.gov/docs/fy23osti/86194.pdf) | US behind-the-meter PV-battery | Perfect forecasts overstate value by 1–8 % against day-ahead forecasts | C\* bill saving 8 % above C3b's (1,106 against 1,022 PLN) |
| Uniejewski and Weron 2021, via [Nitka and Weron 2023](https://doi.org/10.37190/ord230307) | Polish day-ahead bidding | Quantile bidding earns 5–19 % more than point forecasts | Quantile guard bands lose 36 PLN a year (H2) |
| [Matsumoto and Sasanuma 2026](https://doi.org/10.2139/ssrn.6598009) | Japanese day-ahead arbitrage | Guard bands on forecast prices curb trading driven by forecast noise | Guard bands on PV and load keep the battery fuller and cost calendar ageing |
| [Collath et al. 2023](https://doi.org/10.1016/j.apenergy.2023.121531) | LFP arbitrage, lifetime MPC | Ageing cost tuned by lifetime simulation beats a price-based one; a linear calendar term adds 24.9 % lifetime profit | Halving the wear cost moves the break-even by under 10 PLN/kWh; pricing calendar ageing in the LP (C5) adds 27 PLN a year |
| [Lorenz et al. 2026](https://doi.org/10.1016/j.enpol.2025.114952) | 448 German households, 5 years | A dynamic tariff at a similar price level adds 12.7 % to a 10 kWh battery's net gain | The Polish dynamic tariff sits above the regulated one and is the dearest option |
| [Jakus et al. 2025](https://doi.org/10.3390/en18092391) | Croatia, 15-minute net billing | Optimum 3–7 kWh at 200 EUR/kWh; storage fails at 450 EUR/kWh with high sellback | Median break-even 680–1,100 PLN/kWh, about 160–260 EUR/kWh |
| [Michalski et al. 2024](https://doi.org/10.3390/su16135635) | Poland, 5 kWp, hourly net-billing, 2023 prices | Storage lifts sales profit by 35 %; payback exceeds the warranty unless cheap and subsidised | The same verdict, with ageing priced |
| [Neugebauer et al. 2024](https://doi.org/10.3390/en17133075) | Northeast Poland, 30 years | Under net-billing with slow price growth, PV without storage is optimal | No capacity pays at market prices under self-consumption |
| [Wiśniewski and Pawlak 2025](https://doi.org/10.3390/en18246615) | One Polish household, net-billing | 6 kWp with 15 kWh: NPV +599 EUR over 10 years without subsidy | Negative at median prices once fade, standby and fixed cost are priced |
| [Kazanecka et al. 2026](https://doi.org/10.3390/en19051383) | One Polish house, PGE dynamic tariff, four days | Up to 30 % lower daily cost than a fixed tariff | Over a full year, the dynamic tariff is the dearest for a PV household |
| [Savelli 2026](https://zenodo.org/records/19355160) | European market model, 2030–2040 | 10 % more storage capacity cuts storage profit by 8 % | Halving the intra-day spread cuts the value of control by 75 % (PV 1.0) |

Two contrasts stand out. Guard bands lose here because a fuller battery ages faster on the calendar, a cost absent from day-ahead bidding. And Collath et al.'s calendar term, tested here as C5, adds little, because C3b already holds a low state of charge.

The Polish studies that count costs reach the same verdict by other routes. Michalski et al. (2024) leave ageing out of the cash flows and still find storage marginal. Neugebauer et al. (2024) find storage worth adding only if electricity prices rise fast. The two that report gains, Wiśniewski and Pawlak (2025) and Kazanecka et al. (2026), leave out battery replacement or cover only four days. The delayed charging of Angenendt et al. (2018), tested here as C1d, pays under RCE for a reason of its own: it exports the morning PV, when prices are still higher, and stores the midday PV. Euro figures convert at about 4.25 PLN/EUR.

**Two ways of pricing ageing.** The net-value metric charges each year's fade at replacement cost. A 10-year NPV without residual value counts fade only through the capacity it removes within ten years. The two diverge when controllers age the battery differently. For delayed charging against self-consumption, the first finds about 104 PLN a year of slower ageing and the second under 15. Comparing controllers by NPV alone therefore understates those that spare the battery, while an annual ageing charge must never be deducted from an NPV that already pays the capex. The residual-value sensitivity sits between the two.

**Limitations:**

- **Loads:** German 2010 profiles on a Polish calendar, at one location (Warsaw).
- **Prices:** one year, 2026, with a regulated tariff below the market.
- **Ageing:** lab-fitted models. Naumann passes the field check as published; the BLAST models need a fitted factor.
- **Rules:** hourly balancing, the next-month deposit and the refund-cap base follow the sellers' published net-billing terms; the capacity charge tier follows grid import as consumer guides describe it. The legality of grid charging rests on lawyers' readings. The deposit payout at a change of seller from 17 January 2027 may change the deposit's value. A seller's waiver of its fixed fee for battery owners (Enea, on one dynamic offer, worth up to about 270 PLN a year) is not modelled.
- **Planning:** the planners model the meter per quarter-hour and do not plan for netting inside the hour, and the forecast-driven controllers plan with the deposit values of self-consumption's ledger on the development year.
- **PV:** modelled from hourly weather, not measured, so quarter-hour variability is missing.
- **Tariffs:** one dynamic offer, with RCE as the day-ahead price, unchecked against TGE data and with negative prices passed through. Each operator's G12 is modelled with the zone hours its tariff or secondary sources give (Enea's clock hours and Stoen's 2026 layout are from secondary sources), and fixed charges other than the capacity charge are left out.
- **Sample:** the forecast-driven controllers run on 25 of the 74 households.
- **Costs:** from retail sources, not a price index. The 10-year NPV credits no residual value unless stated, so it sees little of a controller's effect on ageing within 10 years, which the net-value metric prices in full. Crediting the life left at year 10 moves break-even prices by 0–65 PLN/kWh without PME2.
- **Selections:** the controller options chosen on the development period (C3b's options, C4's quantiles, C5's scale and reference state of charge, C1d's safety factor, the wear elasticities) were kept after both rounds of corrections, not chosen again.
- **Not modelled:** grid charging in order to export, and PV disconnections from high grid voltage, which a battery could reduce.

**Further work:** deposit learning on a controller's own ledger, measured Polish household loads, and a second year of RCE once the quarter-hour market has a longer record. Battery prices should come from an index. The deposit payout at a change of seller from 2027 should be modelled. A rule that a stock hybrid inverter can run should be tested, combining delayed PV charging with night-rate grid charging under G12.

## 12. Conclusion

Under Polish net-billing at 2026 prices, a home battery does not pay once its ageing is priced, in any of the five operator areas, except at the edge. That edge is a cheap battery added to an existing hybrid inverter, with PME2, on G12 with night-rate grid charging, and it lies closest in the PGE and Energa areas.

Forecast-driven control recovers about 87 % of what perfect foresight adds at PV 1.0, provided it never sells stored energy below the price the house later pays. Quantile guard bands do not help, and pricing calendar ageing in the plan adds about 30 PLN a year. A plain delayed-charging rule adds about 180 PLN a year to self-consumption. Pricing ageing does not shrink the optimal battery; it lowers the price at which any battery pays.

A narrower price spread shrinks the value of control further. For a PV household the cheapest step is a tariff, not a battery: G12 saves 190–290 PLN a year with no investment and no ageing.

## Data, code and sources

All results come from the rce-home-battery repository (MIT licence), with PLAN.md holding every registered design and result in time order and one command per result. The HTW Berlin load profiles are used under their licence and not redistributed; only aggregates are published.

**Data:** quarter-hour RCE from the PSE API; Open-Meteo archive and Previous Runs (archived forecast) APIs; PVGIS hourly PV; HTW Berlin household load profiles; HTW Stromspeicher-Inspektion 2026 (inverter losses); Figgener et al. field data (Zenodo 12091223); Naumann et al. ageing data (Mendeley 10.17632/kxh42bfgtj.1, 10.17632/6hgyr25h8d.1); NREL BLAST-Lite (BSD-3).

**Literature:**

- Angenendt G., Zurmühlen S., Axelsen H., Sauer D.U. (2018), Comparison of different operation strategies for PV battery home storage systems including forecast-based operation strategies, Applied Energy 229, 884–899. [doi](https://doi.org/10.1016/j.apenergy.2018.08.058)
- Cieślak K.J. (2024), Profitability analysis of a prosumer photovoltaic installation in light of changing electricity billing regulations in Poland, Energies 17(15), 3618. [doi](https://doi.org/10.3390/en17153618)
- Collath N., Cornejo M., Engwerth V., Hesse H., Jossen A. (2023), Increasing the lifetime profitability of battery energy storage systems through aging aware operation, Applied Energy 348, 121531. [doi](https://doi.org/10.1016/j.apenergy.2023.121531)
- Figgener J. et al. (2024), Multi-year field measurements of home storage systems and their use in capacity estimation, Nature Energy 9, 1438–1447. [doi](https://doi.org/10.1038/s41560-024-01620-9)
- Goryl W. (2025), Real-world performance and economic evaluation of a residential PV battery energy storage system under variable tariffs: a Polish case study, Energies 18(15), 4090. [doi](https://doi.org/10.3390/en18154090)
- Jakus D., Novaković J., Vasilj J., Jolevski D. (2025), Optimal residential battery storage sizing under ToU tariffs and dynamic electricity pricing, Energies 18(9), 2391. [doi](https://doi.org/10.3390/en18092391)
- Kazanecka E., Matuszewska D., Montuori L., Assadi M., Olczak P. (2026), Evaluation of a home energy management system using one-year data under dynamic tariff conditions, Energies 19(5), 1383. [doi](https://doi.org/10.3390/en19051383)
- Łach K., Jasińska-Biliczak A. (2026), Profitability of investment in photovoltaic panels with energy storage for households: a case study, Annales UMCS sectio H Oeconomia 60(2), 61–74. [link](https://journals.umcs.pl/h/article/view/20069)
- Lorenz C., Bayer D.R., Pruckner M., Staake T., Hopf K. (2026), Do dynamic electricity tariffs change the gains of residential PV-battery systems?, Energy Policy 209, 114952. [doi](https://doi.org/10.1016/j.enpol.2025.114952)
- Matsumoto T., Sasanuma K. (2026), Mitigating the optimizer's curse in forecast-driven battery arbitrage via conservative guard bands, SSRN working paper 6598009. [doi](https://doi.org/10.2139/ssrn.6598009)
- Michalski M., Polański J., Nemś M. (2024), Storing electric energy generated by a photovoltaic installation to increase profit from its sale: case study in Poland, Sustainability 16(13), 5635. [doi](https://doi.org/10.3390/su16135635)
- Mirletz B.T., Laws N.D. (2023), Impacts of dispatch strategies and forecast errors on the economics of behind-the-meter PV-battery systems, NREL/CP-7A40-86194. [pdf](https://docs.nrel.gov/docs/fy23osti/86194.pdf)
- Naumann M., Schimpe M., Keil P., Hesse H.C., Jossen A. (2018), Analysis and modeling of calendar aging of a commercial LiFePO4/graphite cell, Journal of Energy Storage 17, 153–169. [doi](https://doi.org/10.1016/j.est.2018.01.019)
- Naumann M., Spingler F.B., Jossen A. (2020), Analysis and modeling of cycle aging of a commercial LiFePO4/graphite cell, Journal of Power Sources 451, 227666. [doi](https://doi.org/10.1016/j.jpowsour.2019.227666)
- Neugebauer M., d'Obyrn J., Sołowiej P. (2024), Economic analysis of profitability of using energy storage with photovoltaic installation in conditions of northeast Poland, Energies 17(13), 3075. [doi](https://doi.org/10.3390/en17133075)
- Nitka W., Weron R. (2023), Combining predictive distributions of electricity prices: does minimizing the CRPS lead to optimal decisions in day-ahead bidding?, Operations Research and Decisions 33(3), 105–118. [doi](https://doi.org/10.37190/ord230307)
- Savelli I. (2026), Self- and cross-cannibalization in Europe on the path to net zero, preprint of a journal article (doi 10.1177/01956574261467508). [Zenodo](https://zenodo.org/records/19355160)
- Uniejewski B., Weron R. (2021), Regularized quantile regression averaging for probabilistic electricity price forecasting, Energy Economics 95, 105121. Cited here through Nitka and Weron (2023).
- Wiśniewski T., Pawlak M. (2025), Beyond subsidies: economic performance of optimized PV-BESS configurations in Polish residential sector, Energies 18(24), 6615. [doi](https://doi.org/10.3390/en18246615)

**Prices and costs, 2026:**

- [URE tariffs for 2026, average 495.16 PLN/MWh net](https://www.money.pl/gospodarka/stawki-za-prad-w-2026-r-jest-decyzja-prezesa-ure-7233452426144736a.html)
- [G12 zones and rates by seller and operator](https://elektryka.edu.pl/taryfa-g12-godziny/)
- [Enea, Ceny Dynamiczne MAX price list](https://www.enea.pl/media/9295/cennik-oferty-ceny-dynamiczne-max.pdf)
- [Home battery prices, June 2026](https://akademia-fotowoltaiki.pl/magazyn-energii-do-fotowoltaiki-porownanie-ceny/)
- [Installed prices of 10 kWh batteries, 2026](https://cenauslug.pl/poradniki/ile-kosztuje-domowy-magazyn-energii-ceny-oplacalnosc-i-analiza-zwrotu-z-inwestycji)
- [Hybrid inverter and battery costs, spring 2026](https://globenergia.pl/ile-kosztuje-magazyn-energii-na-wiosne-2026/)
- [sun.store Battery Index, October 2026](https://pveurope.eu/tags/sunstore-0)
- [BNEF battery price survey 2025](https://about.bnef.com/insights/clean-energy/lithium-ion-battery-pack-prices/)
- [TAURON Dystrybucja tariff for 2026](https://www.tauron-dystrybucja.pl/-/media/offer-documents/dystrybucja/aktualna-taryfa/taryfa-tauron-dystrybucja-2026_ocr.ashx) and [its gross G rates](https://www.tauron-dystrybucja.pl/-/media/offer-documents/dystrybucja/aktualna-taryfa/stawki-brutto-w-grupach-g-na-rok-2026.ashx)
- [Energa-Operator tariff extract for 2026](https://www.energa.pl/dam/jcr:472be735-1f0c-4743-8a89-b98ab6a22ee4/Wyci%C4%85g%20z%20Taryfy%20Energa-Operator%20S.A.%20dla%20us%C5%82ug%20dystrybucji%20obowi%C4%85zuj%C4%85cej%20od%201%20stycznia%20do%2031%20grudnia%202026%20roku.pdf)
- [Enea Operator tariff extract for 2026](https://www.m.operator.enea.pl/media/3988/enea-operatorwyciag-z-taryfy01022026-31122026pdf.pdf)
- [Stoen Operator tariff for 2026](https://eon.pl/-/media/Eon/Dokumenty/Obsluga-i-pomoc/Wazne-dokumenty/STOEN_Taryfa-dystrybucji_calosc-2026.ashx)
- [E.ON Polska tariff for G groups, 2026](https://eon.pl/-/media/Eon/Dokumenty/Dla-domu/Taryfa-energii-elektrycznej-EON-Polska-SA-dla-Grup-taryfowych-G--obowizuje-od-dnia-01_01_2026.ashx)
- [PGE G11 and G12 rate components, 2026 (secondary source)](https://akademia-fotowoltaiki.pl/pge/)
- [G11 energy prices by seller, 2026 (secondary source)](https://muratordom.pl/prawo/finanse/ile-zaplacisz-za-prad-w-2026-r-aa-1t2X-FBQU-t5cM.html)
