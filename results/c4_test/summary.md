# C4 on the test period (scored once): H1 and H2

C4 = C3b planned on quantile forecasts (export_floor=1.2079, pv_quantile=0.25, load_quantile=0.75); chosen on the development run (results/c4_dev) by the rule
registered in PLAN.md, run once on the stage 2 test sample (25 households, 2025-12-01 to 2026-11-30),
median device, headline ageing (naumann_lfp, lab). C1 and C3b rerun alongside for the weekly series; C3
from stage 2 and C* from stage 1.

- **H1** (C4 earns more net value than C1): weekly block bootstrap, 53 one-week blocks drawn jointly for all
  households, 2 000 replicates, interval of the median over households.
- **H2** (C4 beats C3): against the registered C3 (interval from resampling households, since its weekly series were
  not kept) and against C3b, the same controller on point forecasts (weekly bootstrap).

## PV 1 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | interval from | households better off |
|---|---|---|---|---|
| C4 - C1 | 316 | 63 to 599 | weekly | 100% |
| C4 - C3b | -27 | -43 to -13 | weekly | 0% |
| C4 - C3 | 182 | 149 to 242 | households | 100% |
| C3b - C1 | 347 | 91 to 629 | weekly | 100% |

Share of C*'s gain over C1: C4 81%, C3b 89%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 739.05 | 0.00 | 1,203.94 | 0.00 | 185.38 | 0.48 | 1.78 | 1,245.61 |
| C3b | 982.17 | 729.17 | 1,976.54 | 499.66 | 169.94 | 0.35 | 1.65 | 1,154.96 |
| C4 | 980.36 | 691.50 | 1,978.06 | 472.89 | 165.76 | 0.38 | 1.69 | 1,181.27 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -308 | -317 |
| lfp_250ah | lab | 482 | 472 |
| lfp_sony_murata | field | -372 | -401 |
| lfp_sony_murata | lab | 330 | 299 |
| naumann_lfp | field | -408 | -460 |
| naumann_lfp | lab | -166 | -212 |
| naumann_lfp | pack | -545 | -602 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | interval from | households better off |
|---|---|---|---|---|
| C4 - C1 | 162 | 13 to 339 | weekly | 100% |
| C4 - C3b | -37 | -62 to -18 | weekly | 0% |
| C4 - C3 | 100 | 66 to 126 | households | 100% |
| C3b - C1 | 213 | 53 to 368 | weekly | 100% |

Share of C*'s gain over C1: C4 62%, C3b 74%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 737.84 | 0.00 | 952.41 | 437.77 | 200.55 | 0.54 | 1.90 | 1,328.95 |
| C3b | 799.96 | 229.32 | 1,368.21 | 1,045.23 | 177.33 | 0.38 | 1.69 | 1,185.11 |
| C4 | 784.75 | 218.89 | 1,383.39 | 1,033.29 | 175.31 | 0.41 | 1.73 | 1,213.94 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -567 | -583 |
| lfp_250ah | lab | 238 | 218 |
| lfp_sony_murata | field | -624 | -664 |
| lfp_sony_murata | lab | 100 | 65 |
| naumann_lfp | field | -681 | -719 |
| naumann_lfp | lab | -425 | -465 |
| naumann_lfp | pack | -818 | -870 |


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
