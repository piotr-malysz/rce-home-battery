# Question 3: compression of the RCE spread

Design registered in PLAN.md ("Spread compression (question 3), design") before the run. RCE' = daily mean + f x (RCE -
daily mean) per local day, f = 1 (as observed), 0.75 and 0.50; import tariff unchanged. 25 households of
the test sample, median device, 2025-12-01 to 2026-11-30. Baseline C3b and C1 below 10 kWh from the H3 sweep; C1
at 10 kWh rerun here matches it to 0.00 PLN/yr.

## PV 1 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 747 | 949 | 1,133 | 274 (253 to 280) | 377 (356 to 424) | 72% | 1,086 |
| 75% | 659 | 744 | 918 | 184 (165 to 203) | 245 (236 to 273) | 71% | 866 |
| 50% | 660 | 610 | 752 | 95 (75 to 120) | 133 (118 to 137) | 79% | 595 |

## PV 1.5 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 743 | 769 | 972 | 156 (133 to 163) | 265 (251 to 277) | 55% | 616 |
| 75% | 568 | 580 | 756 | 168 (158 to 192) | 192 (184 to 209) | 90% | 344 |
| 50% | 504 | 515 | 620 | 189 (160 to 214) | 153 (146 to 167) | 126% | 132 |

## Break-even battery price (PLN/kWh installed, median over households; capacities 2.5-10 kWh, 10 years)

| spread | PME2 | controller | PV | break-even, fade valued | break-even, no fade | pays at 1 500-3 000 |
|---|---|---|---|---|---|---|
| 100% | no | C1 | 1 | 590 | 680 | 0% |
| 75% | no | C1 | 1 | 530 | 610 | 0% |
| 50% | no | C1 | 1 | 630 | 720 | 0% |
| 100% | no | C1 | 1.5 | 750 | 860 | 0% |
| 75% | no | C1 | 1.5 | 520 | 600 | 0% |
| 50% | no | C1 | 1.5 | 460 | 530 | 0% |
| 100% | no | C3b | 1 | 1,020 | 1,130 | 0% |
| 75% | no | C3b | 1 | 790 | 850 | 0% |
| 50% | no | C3b | 1 | 510 | 580 | 0% |
| 100% | no | C3b | 1.5 | 950 | 1,070 | 0% |
| 75% | no | C3b | 1.5 | 550 | 620 | 0% |
| 50% | no | C3b | 1.5 | 470 | 530 | 0% |
| 100% | yes | C1 | 1 | 640 | 700 | 0% |
| 75% | yes | C1 | 1 | 570 | 620 | 0% |
| 50% | yes | C1 | 1 | 680 | 730 | 0% |
| 100% | yes | C1 | 1.5 | 750 | 860 | 0% |
| 75% | yes | C1 | 1.5 | 520 | 600 | 0% |
| 50% | yes | C1 | 1.5 | 460 | 530 | 0% |
| 100% | yes | C3b | 1 | 1,030 | 1,130 | 0% |
| 75% | yes | C3b | 1 | 800 | 850 | 0% |
| 50% | yes | C3b | 1 | 550 | 620 | 0% |
| 100% | yes | C3b | 1.5 | 950 | 1,070 | 0% |
| 75% | yes | C3b | 1.5 | 550 | 620 | 0% |
| 50% | yes | C3b | 1.5 | 470 | 530 | 0% |
