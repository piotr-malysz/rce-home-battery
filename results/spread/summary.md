# Question 3: compression of the RCE spread

Design registered in PLAN.md ("Spread compression (question 3), design") before the run. RCE' = daily mean + f x (RCE -
daily mean) per local day, f = 1 (as observed), 0.75 and 0.50; import tariff unchanged. 25 households of
the test sample, median device, 2025-12-01 to 2026-11-30. Baseline C3b and C1 below 10 kWh from the H3 sweep; C1
at 10 kWh rerun here matches it to 0.00 PLN/yr.

## PV 1 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 739 | 982 | 1,081 | 347 (337 to 360) | 389 (376 to 424) | 89% | 729 |
| 75% | 653 | 737 | 875 | 245 (222 to 266) | 259 (242 to 281) | 94% | 516 |
| 50% | 648 | 604 | 725 | 143 (118 to 163) | 144 (133 to 158) | 97% | 319 |

## PV 1.5 kWp per MWh: 10 kWh battery (PLN/yr, median over households; net = saving less headline ageing cost)

| spread | saving C1 | saving C3b | saving C* | C3b - C1 net | C* - C1 net | C3b share of C*'s gain | C3b battery export, kWh |
|---|---|---|---|---|---|---|---|
| 100% | 738 | 800 | 929 | 213 (185 to 227) | 261 (252 to 288) | 74% | 229 |
| 75% | 557 | 596 | 707 | 215 (197 to 238) | 211 (197 to 226) | 99% | 96 |
| 50% | 496 | 502 | 559 | 199 (164 to 230) | 192 (175 to 203) | 103% | 19 |

## Break-even battery price (PLN/kWh installed, median over households; capacities 2.5-10 kWh, 10 years)

| spread | PME2 | controller | PV | break-even, fade valued | break-even, no fade | pays at 1 500-3 000 |
|---|---|---|---|---|---|---|
| 100% | no | C1 | 1 | 580 | 670 | 0% |
| 75% | no | C1 | 1 | 520 | 590 | 0% |
| 50% | no | C1 | 1 | 610 | 700 | 0% |
| 100% | no | C1 | 1.5 | 720 | 810 | 0% |
| 75% | no | C1 | 1.5 | 510 | 580 | 0% |
| 50% | no | C1 | 1.5 | 440 | 510 | 0% |
| 100% | no | C3b | 1 | 1,070 | 1,200 | 0% |
| 75% | no | C3b | 1 | 770 | 840 | 0% |
| 50% | no | C3b | 1 | 510 | 570 | 0% |
| 100% | no | C3b | 1.5 | 960 | 1,070 | 0% |
| 75% | no | C3b | 1.5 | 580 | 640 | 0% |
| 50% | no | C3b | 1.5 | 460 | 510 | 0% |
| 100% | yes | C1 | 1 | 750 | 810 | 0% |
| 75% | yes | C1 | 1 | 670 | 720 | 0% |
| 50% | yes | C1 | 1 | 680 | 730 | 0% |
| 100% | yes | C1 | 1.5 | 770 | 830 | 0% |
| 75% | yes | C1 | 1.5 | 600 | 630 | 0% |
| 50% | yes | C1 | 1.5 | 520 | 540 | 0% |
| 100% | yes | C3b | 1 | 1,120 | 1,200 | 0% |
| 75% | yes | C3b | 1 | 800 | 860 | 0% |
| 50% | yes | C3b | 1 | 650 | 660 | 0% |
| 100% | yes | C3b | 1.5 | 960 | 1,070 | 0% |
| 75% | yes | C3b | 1.5 | 640 | 690 | 0% |
| 50% | yes | C3b | 1.5 | 530 | 570 | 0% |
