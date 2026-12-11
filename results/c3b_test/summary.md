# C3b on the test period (scored once)

C3b = C3 with export_floor=import; deposit learning: c1. Chosen on the development run (results/c3_dev) by the rule
registered in PLAN.md, then run once on the stage 2 test sample (25 households, 2025-12-01 to
2026-11-30), median device, headline ageing. C1 and C* from stage 1, C2 and C3 from stage 2.

## PV 1 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | 235 (223 to 249) | 100% | 58% | 967 | 1,730 | 275 |
| C3_naive | 195 (177 to 201) | 100% | 50% | 1,735 | 2,378 | 694 |
| C3 | 195 (177 to 201) | 100% | 50% | 1,735 | 2,378 | 694 |
| C3b | 274 (253 to 280) | 100% | 72% | 1,086 | 2,103 | 560 |

C3b - C3: median 73 PLN/yr (95 % interval of the median 69 to 80); better for
100% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -396 |
| lfp_250ah | lab | 431 |
| lfp_sony_murata | field | -447 |
| lfp_sony_murata | lab | 272 |
| naumann_lfp | field | -490 |
| naumann_lfp | lab | -240 |
| naumann_lfp | pack | -633 |

## PV 1.5 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | 9 (-9 to 15) | 56% | 3% | 545 | 1,204 | 798 |
| C3_naive | 30 (-7 to 52) | 64% | 11% | 1,859 | 2,106 | 1,600 |
| C3 | 30 (-7 to 52) | 64% | 11% | 1,859 | 2,106 | 1,600 |
| C3b | 156 (133 to 163) | 100% | 55% | 616 | 1,568 | 1,166 |

C3b - C3: median 125 PLN/yr (95 % interval of the median 110 to 145); better for
100% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -609 |
| lfp_250ah | lab | 200 |
| lfp_sony_murata | field | -679 |
| lfp_sony_murata | lab | 52 |
| naumann_lfp | field | -747 |
| naumann_lfp | lab | -482 |
| naumann_lfp | pack | -895 |

