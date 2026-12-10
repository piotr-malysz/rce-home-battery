# G12 per operator

Design registered in PLAN.md ("G12 per operator, design") before the runs. 25 households of the test sample, 10 kWh /
5 kW, median device, headline ageing, local clock time. Each operator with its own 2026 rates and its seller's
prices; G12 zones as the operator sets them (PGE: 15-17 instead of 13-15 from April to September). "vs cheapest" is
against the household's cheaper tariff without a battery in the same area, G11 or G12.

## PV 1 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,662 | 1,370 | 289 | 100% |
| Tauron | 1,321 | 1,129 | 192 | 100% |
| Enea | 1,322 | 1,133 | 182 | 100% |
| Energa | 1,656 | 1,384 | 272 | 100% |
| Stoen | 1,291 | 1,068 | 223 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -751 | -553 | -408 | -638 | -443 | -86 |
| Tauron | -834 | -645 | -437 | -765 | -566 | -310 |
| Enea | -833 | -637 | -434 | -766 | -576 | -286 |
| Energa | -739 | -539 | -394 | -631 | -439 | -99 |
| Stoen | -873 | -690 | -475 | -793 | -594 | -362 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -86 | 720 | 1,030 |
| Tauron | C3b-g G12 100% | -310 | 570 | 820 |
| Enea | C3b-g G12 100% | -286 | 580 | 830 |
| Energa | C3b-g G12 100% | -99 | 720 | 1,030 |
| Stoen | C3b-g G12 100% | -362 | 540 | 770 |

## PV 1.5 kWp per MWh

Without a battery (PLN/yr, medians):

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,208 | 807 | 298 | 100% |
| Tauron | 822 | 566 | 201 | 100% |
| Enea | 819 | 559 | 211 | 100% |
| Energa | 1,197 | 790 | 282 | 100% |
| Stoen | 775 | 514 | 225 | 100% |

With 10 kWh: gain against the cheapest no-battery tariff in the area, net of headline ageing (PLN/yr, medians):

| operator | C1 G11 | C1d G11 | C3b G11 | C1 G12 | C1d G12 | C3b-g G12 |
|---|---|---|---|---|---|---|
| PGE | -835 | -666 | -634 | -737 | -547 | -349 |
| Tauron | -947 | -764 | -722 | -891 | -688 | -537 |
| Enea | -936 | -768 | -705 | -895 | -709 | -566 |
| Energa | -849 | -662 | -640 | -746 | -549 | -362 |
| Stoen | -979 | -823 | -751 | -925 | -717 | -590 |

Best option per household, and the break-even price of 10 kWh for the most common best option (fade proportional,
10 years, against the cheapest no-battery tariff, median household):

| operator | best option (share of households) | its net gain, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| PGE | C3b-g G12 100% | -349 | 580 | 830 |
| Tauron | C3b-g G12 100% | -537 | 470 | 670 |
| Enea | C3b-g G12 100% | -566 | 430 | 620 |
| Energa | C3b-g G12 100% | -362 | 580 | 830 |
| Stoen | C3b-g G12 100% | -590 | 430 | 620 |


## Zone layout and clock basis, mean rates, PV 1.0

Same rates, different night zones: PGE's seasonal afternoon hours, and the standard layout on winter-time meter
clocks (zones one hour later on the local clock in summer). Saving against C0 on the same layout; net = saving less
headline ageing (PLN/yr, medians over households).

| layout (mean rates) | C0 bill | C1 saving | C1 net | C1d saving | C1d net | C3b-g saving | C3b-g net |
|---|---|---|---|---|---|---|---|
| standard | 1,218 | 522 | -719 | 622 | -528 | 921 | -227 |
| PGE layout | 1,210 | 523 | -721 | 619 | -530 | 923 | -225 |
| winter-time clocks | 1,266 | 591 | -651 | 686 | -453 | 999 | -172 |

