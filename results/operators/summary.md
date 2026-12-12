# G12 per operator

Design registered in PLAN.md ("G12 per operator, design") before the runs. 25 households of the test sample, 10 kWh /
5 kW, median device, headline ageing, local clock time. Each operator with its own 2026 rates and its seller's
prices; G12 zones as the operator sets them (PGE: 15-17 instead of 13-15 from April to September). "vs cheapest" is
against the household's cheaper tariff without a battery in the same area, G11 or G12.

## PV 1 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,661 | 1,368 | 289 | 100% |
| Tauron | 1,320 | 1,127 | 193 | 100% |
| Enea | 1,320 | 1,131 | 187 | 100% |
| Energa | 1,654 | 1,385 | 273 | 100% |
| Stoen | 1,290 | 1,067 | 224 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -735 | -539 | -467 | -630 | -420 | -69 |
| Tauron | -820 | -630 | -518 | -751 | -557 | -306 |
| Enea | -819 | -627 | -498 | -753 | -566 | -264 |
| Energa | -725 | -529 | -461 | -623 | -417 | -73 |
| Stoen | -859 | -679 | -556 | -780 | -585 | -358 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -69 | 750 | 950 |
| Tauron | C3b-g G12 100% | -306 | 590 | 750 |
| Enea | C3b-g G12 100% | -264 | 600 | 740 |
| Energa | C3b-g G12 100% | -73 | 750 | 940 |
| Stoen | C3b-g G12 100% | -358 | 550 | 700 |

## PV 1.5 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,202 | 805 | 299 | 100% |
| Tauron | 822 | 566 | 197 | 100% |
| Enea | 819 | 559 | 212 | 100% |
| Energa | 1,191 | 791 | 282 | 100% |
| Stoen | 775 | 511 | 225 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -826 | -653 | -676 | -725 | -532 | -339 |
| Tauron | -940 | -757 | -768 | -887 | -678 | -531 |
| Enea | -928 | -760 | -759 | -885 | -697 | -562 |
| Energa | -840 | -652 | -678 | -734 | -537 | -340 |
| Stoen | -975 | -816 | -800 | -924 | -707 | -580 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -339 | 590 | 620 |
| Tauron | C3b-g G12 100% | -531 | 470 | 480 |
| Enea | C3b-g G12 100% | -562 | 440 | 460 |
| Energa | C3b-g G12 100% | -340 | 590 | 620 |
| Stoen | C3b-g G12 100% | -580 | 440 | 450 |


## Zone layout and clock basis, mean rates, PV 1.0

Same rates, different night zones: PGE's seasonal afternoon hours, and the standard layout on winter-time meter
clocks (zones one hour later on the local clock in summer). Saving against C0 on the same layout; net = saving less
headline ageing (PLN/yr, medians over households).

| layout (mean rates) | C0 bill | C1 saving | C1 net | C1d saving | C1d net | C3b-g saving | C3b-g net |
|---|---|---|---|---|---|---|---|
| standard | 1,218 | 535 | -710 | 632 | -515 | 958 | -205 |
| PGE layout | 1,212 | 534 | -712 | 631 | -514 | 958 | -206 |
| winter-time clocks | 1,274 | 601 | -646 | 704 | -442 | 1,031 | -145 |

