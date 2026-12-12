# C3b on the test period (scored once)

C3b = C3 with export_floor=import; deposit learning: c1. Chosen on the development run (results/c3_dev) by the rule
registered in PLAN.md, then run once on the stage 2 test sample (25 households, 2025-12-01 to
2026-11-30), median device, headline ageing. C1 and C* from stage 1, C2 and C3 from stage 2.

## PV 1 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | 143 (137 to 173) | 100% | 46% | 920 | 1,700 | 239 |
| C3_naive | 252 (222 to 357) | 100% | 85% | 1,185 | 1,897 | 592 |
| C3 | 252 (222 to 357) | 100% | 85% | 1,185 | 1,897 | 592 |
| C3b | 272 (249 to 343) | 100% | 87% | 897 | 1,875 | 485 |

C3b - C3: median 21 PLN/yr (95 % interval of the median -7 to 30); better for
60% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -344 |
| lfp_250ah | lab | 484 |
| lfp_sony_murata | field | -396 |
| lfp_sony_murata | lab | 373 |
| naumann_lfp | field | -420 |
| naumann_lfp | lab | -168 |
| naumann_lfp | pack | -559 |

## PV 1.5 kWp per MWh of annual load

| vs C1 | net value gained, PLN/yr | better off | share of C*'s gain | battery export, kWh | grid import, kWh | forfeited, PLN |
|---|---|---|---|---|---|---|
| C2 | -13 (-80 to 14) | 44% | -5% | 585 | 1,295 | 788 |
| C3_naive | 119 (98 to 210) | 100% | 69% | 1,231 | 1,499 | 1,519 |
| C3 | 119 (98 to 210) | 100% | 69% | 1,231 | 1,499 | 1,519 |
| C3b | 124 (113 to 189) | 100% | 70% | 583 | 1,461 | 1,157 |

C3b - C3: median -1 PLN/yr (95 % interval of the median -11 to 18); better for
48% of households.

C3b net value by ageing model and scenario (median, PLN/yr):

| model | scenario | net_value_pln |
|---|---|---|
| lfp_250ah | field | -496 |
| lfp_250ah | lab | 343 |
| lfp_sony_murata | field | -527 |
| lfp_sony_murata | lab | 221 |
| naumann_lfp | field | -556 |
| naumann_lfp | lab | -305 |
| naumann_lfp | pack | -699 |

