# C3b on the test period (scored once)

C3b = C3 with export_floor=1.21; deposit learning: c1. Chosen on the development run (results/c3_dev) by the rule
registered in PLAN.md, then run once on the stage 2 test sample (25 households, 2025-12-01 to
2026-11-30), median device, headline ageing. C1 and C* from stage 1, C2 and C3 from stage 2.

## PV 1 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | 271 (258 to 294) | 100% | 68% | 642 | 1,540 | 212 |
| C3_naive | 178 (167 to 186) | 100% | 45% | 1,691 | 2,571 | 762 |
| C3 | 135 (102 to 176) | 100% | 37% | 1,062 | 2,285 | 356 |
| C3b | 345 (336 to 361) | 100% | 88% | 727 | 1,976 | 496 |

C3b - C3: median 213 PLN/yr (95 % interval of the median 174 to 268); better for
100% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -307 |
| lfp_250ah | lab | 482 |
| lfp_sony_murata | field | -372 |
| lfp_sony_murata | lab | 330 |
| naumann_lfp | field | -408 |
| naumann_lfp | lab | -166 |
| naumann_lfp | pack | -545 |

## PV 1.5 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | 39 (31 to 53) | 88% | 15% | 222 | 1,065 | 635 |
| C3_naive | 34 (20 to 52) | 76% | 13% | 1,445 | 2,150 | 1,470 |
| C3 | 37 (27 to 79) | 92% | 15% | 1,033 | 1,947 | 1,287 |
| C3b | 213 (185 to 227) | 100% | 74% | 227 | 1,368 | 1,045 |

C3b - C3: median 144 PLN/yr (95 % interval of the median 108 to 161); better for
100% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -567 |
| lfp_250ah | lab | 238 |
| lfp_sony_murata | field | -624 |
| lfp_sony_murata | lab | 100 |
| naumann_lfp | field | -681 |
| naumann_lfp | lab | -425 |
| naumann_lfp | pack | -818 |

