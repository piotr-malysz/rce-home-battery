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
| C4 - C1 | 239 | 70 to 480 | weekly | 100% |
| C4 - C3b | -36 | -49 to -19 | weekly | 0% |
| C4 - C3 | -24 | -60 to 11 | households | 44% |
| C3b - C1 | 272 | 102 to 532 | weekly | 100% |

Share of C*'s gain over C1: C4 74%, C3b 87%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 840.00 | 0.00 | 1,187.18 | 0.00 | 185.41 | 0.48 | 1.78 | 1,245.73 |
| C3b | 1,022.14 | 897.44 | 1,875.10 | 485.41 | 192.08 | 0.31 | 1.68 | 1,172.84 |
| C4 | 1,013.49 | 863.87 | 1,888.16 | 474.77 | 187.69 | 0.35 | 1.71 | 1,200.02 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -344 | -363 |
| lfp_250ah | lab | 484 | 462 |
| lfp_sony_murata | field | -396 | -426 |
| lfp_sony_murata | lab | 373 | 328 |
| naumann_lfp | field | -420 | -462 |
| naumann_lfp | lab | -168 | -207 |
| naumann_lfp | pack | -559 | -603 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | interval from | households better off |
|---|---|---|---|---|
| C4 - C1 | 86 | -69 to 257 | weekly | 100% |
| C4 - C3b | -39 | -62 to -19 | weekly | 0% |
| C4 - C3 | -32 | -44 to -29 | households | 4% |
| C3b - C1 | 124 | -21 to 288 | weekly | 100% |

Share of C*'s gain over C1: C4 46%, C3b 70%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | import_kwh | forfeited_pln | efc_per_year | mean_soc | fade_pp_per_year | ageing_cost_pln |
|---|---|---|---|---|---|---|---|---|
| C1 | 870.25 | 0.00 | 927.22 | 467.78 | 200.56 | 0.54 | 1.90 | 1,329.02 |
| C3b | 888.59 | 583.01 | 1,460.94 | 1,157.10 | 192.82 | 0.35 | 1.72 | 1,206.51 |
| C4 | 882.10 | 550.73 | 1,480.57 | 1,161.17 | 190.34 | 0.38 | 1.77 | 1,236.63 |

Net value by ageing model and scenario (median, PLN/yr):

| model | scenario | C3b | C4 |
|---|---|---|---|
| lfp_250ah | field | -496 | -520 |
| lfp_250ah | lab | 343 | 330 |
| lfp_sony_murata | field | -527 | -567 |
| lfp_sony_murata | lab | 221 | 191 |
| naumann_lfp | field | -556 | -597 |
| naumann_lfp | lab | -305 | -334 |
| naumann_lfp | pack | -699 | -752 |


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
