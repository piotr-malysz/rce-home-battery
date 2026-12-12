# G12 per operator

Design registered in PLAN.md ("G12 per operator, design") before the runs. 25 households of the test sample, 10 kWh /
5 kW, median device, headline ageing, local clock time. Each operator with its own 2026 rates and its seller's
prices; G12 zones as the operator sets them (PGE: 15-17 instead of 13-15 from April to September). "vs cheapest" is
against the household's cheaper tariff without a battery in the same area, G11 or G12.

## PV 1 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,886 | 1,616 | 290 | 100% |
| Tauron | 1,553 | 1,361 | 196 | 100% |
| Enea | 1,554 | 1,364 | 190 | 100% |
| Energa | 1,880 | 1,619 | 276 | 100% |
| Stoen | 1,524 | 1,302 | 225 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -641 | -508 | -389 | -543 | -358 | -96 |
| Tauron | -730 | -580 | -424 | -663 | -471 | -301 |
| Enea | -728 | -584 | -415 | -666 | -482 | -312 |
| Energa | -629 | -494 | -390 | -540 | -349 | -111 |
| Stoen | -771 | -616 | -464 | -691 | -499 | -352 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -96 | 710 | 950 |
| Tauron | C3b-g G12 100% | -301 | 580 | 750 |
| Enea | C3b-g G12 100% | -312 | 570 | 770 |
| Energa | C3b-g G12 100% | -111 | 700 | 940 |
| Stoen | C3b-g G12 100% | -352 | 540 | 710 |

## PV 1.5 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,478 | 1,093 | 301 | 100% |
| Tauron | 1,148 | 869 | 207 | 100% |
| Enea | 1,153 | 846 | 191 | 100% |
| Energa | 1,467 | 1,087 | 290 | 100% |
| Stoen | 1,123 | 814 | 240 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -718 | -570 | -604 | -610 | -456 | -235 |
| Tauron | -831 | -664 | -647 | -749 | -580 | -429 |
| Enea | -814 | -650 | -637 | -756 | -589 | -471 |
| Energa | -732 | -566 | -573 | -594 | -458 | -266 |
| Stoen | -866 | -703 | -678 | -778 | -615 | -473 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -235 | 630 | 710 |
| Tauron | C3b-g G12 100% | -429 | 530 | 550 |
| Enea | C3b-g G12 100% | -471 | 480 | 520 |
| Energa | C3b-g G12 100% | -266 | 630 | 690 |
| Stoen | C3b-g G12 100% | -473 | 490 | 520 |


## Zone layout and clock basis, mean rates, PV 1.0

Same rates, different night zones: PGE's seasonal afternoon hours, and the standard layout on winter-time meter
clocks (zones one hour later on the local clock in summer). Saving against C0 on the same layout; net = saving less
headline ageing (PLN/yr, medians over households).

| layout (mean rates) | C0 bill | C1 saving | C1 net | C1d saving | C1d net | C3b-g saving | C3b-g net |
|---|---|---|---|---|---|---|---|
| standard | 1,447 | 628 | -623 | 721 | -434 | 905 | -239 |
| PGE layout | 1,447 | 626 | -623 | 721 | -437 | 898 | -237 |
| winter-time clocks | 1,519 | 690 | -554 | 789 | -370 | 966 | -171 |

