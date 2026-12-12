# C4 on the test period (scored once): H1 and H2

C4 = C3b planned on quantile forecasts (export_floor=import, pv_quantile=0.25, load_quantile=0.75); chosen on the development run (results/c4_dev) by the rule
registered in PLAN.md, run once on the stage 2 test sample (25 households, 2025-12-01 to 2026-11-30),
median device, headline ageing (naumann_lfp, lab). C1 and C3b rerun alongside for the weekly series; C3
from stage 2 and C* from stage 1.

- **H1** (C4 earns more net value than C1): weekly block bootstrap, 53 one-week blocks drawn within their season and
  jointly for all households, 2 000 replicates, interval of the median over households.
- **H2** (C4 beats C3): against the registered C3 (interval from resampling households, since its weekly series were
  not kept) and against C3b, the same controller on point forecasts (weekly bootstrap).

## PV 1 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | interval from | households better off |
|---|---|---|---|---|
| C4 - C1 | 246 | 52 to 491 | weekly | 100% |
| C4 - C3b | -20 | -30 to -10 | weekly | 0% |
| C4 - C3 | 55 | 51 to 67 | households | 96% |
| C3b - C1 | 274 | 76 to 524 | weekly | 100% |

Share of C*'s gain over C1: C4 66%, C3b 72%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 746.81 | 0.00 | 1,187.21 | 0.00 | 185.41 | 0.48 | 1.78 | 1,245.73 |
| C3b | 948.97 | 1,085.90 | 2,103.13 | 560.28 | 178.98 | 0.36 | 1.70 | 1,193.37 |
| C4 | 934.55 | 1,034.41 | 2,111.40 | 532.20 | 172.69 | 0.38 | 1.73 | 1,212.77 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -396 | -392 |
| lfp_250ah | lab | 431 | 414 |
| lfp_sony_murata | field | -447 | -464 |
| lfp_sony_murata | lab | 272 | 254 |
| naumann_lfp | field | -490 | -513 |
| naumann_lfp | lab | -240 | -261 |
| naumann_lfp | pack | -633 | -656 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | interval from | households better off |
|---|---|---|---|---|
| C4 - C1 | 127 | -53 to 278 | weekly | 100% |
| C4 - C3b | -28 | -44 to -10 | weekly | 0% |
| C4 - C3 | 96 | 82 to 111 | households | 100% |
| C3b - C1 | 156 | -31 to 306 | weekly | 100% |

Share of C*'s gain over C1: C4 46%, C3b 55%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 743.29 | 0.00 | 927.24 | 445.60 | 200.56 | 0.54 | 1.90 | 1,329.02 |
| C3b | 769.36 | 616.02 | 1,567.61 | 1,166.39 | 184.71 | 0.39 | 1.74 | 1,216.50 |
| C4 | 752.77 | 576.87 | 1,572.00 | 1,143.74 | 178.07 | 0.42 | 1.77 | 1,242.05 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -609 | -618 |
| lfp_250ah | lab | 200 | 188 |
| lfp_sony_murata | field | -679 | -700 |
| lfp_sony_murata | lab | 52 | 22 |
| naumann_lfp | field | -747 | -763 |
| naumann_lfp | lab | -482 | -506 |
| naumann_lfp | pack | -895 | -920 |


## Development run (results/c4_dev)

# C4, development run

Households: h06, h05, h33, h22, h73, h48, h67, h32, h64, h21

            net gain over C1, median  households better off  share of C*'s gain  battery_export_kwh  import_kwh  forfeited_pln     efc  mean_soc
controller                                                                                                                                      
Cstar_head                     415.0                    1.0                1.00              687.63     1599.70         107.84  221.27      0.33
Q0                             308.0                    1.0                0.85              342.99     1843.60           0.00  159.76      0.35
QG10                           194.0                    1.0                0.47              254.40     1936.68           0.00  140.95      0.40
QG25                           292.0                    1.0                0.78              326.15     1825.51           0.00  158.66      0.38
QS3                            117.0                    1.0                0.27              257.70     2398.63           0.00   93.98      0.29
