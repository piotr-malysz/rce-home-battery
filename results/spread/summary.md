# Question 3: compression of the RCE spread

Design registered in PLAN.md ("Spread compression (question 3), design") before the run. RCE' = daily mean + f x (RCE -
daily mean) per local day, f = 1 (as observed), 0.75 and 0.50; import tariff unchanged. 25 households of
the test sample, median device, 2025-12-01 to 2026-11-30. Baseline C3b and C1 below 10 kWh from the H3 sweep; C1
at 10 kWh rerun here matches it to 0.00 PLN/yr.

## PV 1 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 840 | 1,022 | 1,106 | 272 (249 to 343) | 390 (259 to 424) | 87% | 897 |
| 75% | 752 | 757 | 905 | 155 (138 to 202) | 250 (195 to 275) | 78% | 723 |
| 50% | 747 | 636 | 848 | 68 (53 to 82) | 134 (104 to 154) | 74% | 503 |

## PV 1.5 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 870 | 889 | 1,129 | 124 (113 to 189) | 264 (214 to 284) | 70% | 583 |
| 75% | 672 | 701 | 873 | 150 (128 to 245) | 222 (201 to 235) | 87% | 339 |
| 50% | 581 | 603 | 714 | 213 (110 to 243) | 191 (173 to 197) | 117% | 205 |

## Break-even battery price (PLN/kWh installed, median over households; capacities 2.5-10 kWh, 10 years)

| spread | PME2 | controller | PV | break-even, fade valued | break-even, no fade | pays at 1 500-3 000 |
|---|---|---|---|---|---|---|
| 100% | no | C1 | 1 | 680 | 770 | 0% |
| 75% | no | C1 | 1 | 610 | 690 | 0% |
| 50% | no | C1 | 1 | 650 | 720 | 0% |
| 100% | no | C1 | 1.5 | 860 | 990 | 0% |
| 75% | no | C1 | 1.5 | 640 | 740 | 0% |
| 50% | no | C1 | 1.5 | 500 | 590 | 0% |
| 100% | no | C3b | 1 | 1,100 | 1,210 | 0% |
| 75% | no | C3b | 1 | 810 | 900 | 0% |
| 50% | no | C3b | 1 | 520 | 590 | 0% |
| 100% | no | C3b | 1.5 | 1,140 | 1,260 | 1% |
| 75% | no | C3b | 1.5 | 760 | 850 | 0% |
| 50% | no | C3b | 1.5 | 570 | 630 | 0% |
| 100% | yes | C1 | 1 | 730 | 790 | 0% |
| 75% | yes | C1 | 1 | 650 | 720 | 0% |
| 50% | yes | C1 | 1 | 700 | 790 | 0% |
| 100% | yes | C1 | 1.5 | 860 | 990 | 0% |
| 75% | yes | C1 | 1.5 | 640 | 740 | 0% |
| 50% | yes | C1 | 1.5 | 500 | 590 | 0% |
| 100% | yes | C3b | 1 | 1,100 | 1,210 | 0% |
| 75% | yes | C3b | 1 | 810 | 900 | 0% |
| 50% | yes | C3b | 1 | 620 | 650 | 0% |
| 100% | yes | C3b | 1.5 | 1,140 | 1,260 | 1% |
| 75% | yes | C3b | 1.5 | 760 | 850 | 0% |
| 50% | yes | C3b | 1.5 | 570 | 630 | 0% |
