# C5 and C1d on the test period (scored once): H6

C5 = C3b with the calendar ageing cost of holding energy in the plan (calendar_scale=1.0); chosen on the development run
(results/c5_dev) by the rule registered in PLAN.md. C1d = C1 with forecast-based delayed charging (safety 0.8).
Run once on the stage 2 test sample (25 households, 2025-12-01 to 2026-11-30), median device, headline
ageing (naumann_lfp, lab); C1 and C3b rerun alongside for the weekly series; C* from stage 1.
Intervals: weekly block bootstrap, 53 one-week blocks drawn within their season and jointly for all households,
2 000 replicates, interval of the median over households. **H6:** C5 earns more net value than C3b after headline ageing.

## PV 1 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | households better off |
|---|---|---|---|
| C5 - C3b (H6) | 24 | 17 to 33 | 100% |
| C5 - C1 | 298 | 102 to 543 | 100% |
| C3b - C1 | 274 | 76 to 524 | 100% |
| C1d - C1 | 184 | 167 to 213 | 100% |

Share of C*'s gain over C1: C5 78%, C3b 72%, C1d 46%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 746.81 | 0.00 | 1,833.40 | 1,187.21 | 185.41 | 0.48 | 1.78 | 0.73 | 1,245.73 | -528.29 |
| C3b | 948.97 | 1,085.90 | 2,724.64 | 2,103.13 | 178.98 | 0.36 | 1.70 | 0.68 | 1,193.37 | -240.29 |
| C5 | 943.01 | 1,084.21 | 2,729.89 | 2,110.11 | 177.63 | 0.33 | 1.67 | 0.68 | 1,166.41 | -214.80 |
| C1d | 832.57 | 0.00 | 1,869.88 | 1,231.72 | 179.60 | 0.40 | 1.63 | 0.71 | 1,141.78 | -315.15 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 16 | 100% | 157 | 100% | -378 |
| lfp_250ah | lab | 6 | 96% | 115 | 100% | 437 |
| lfp_sony_murata | field | 27 | 100% | 166 | 100% | -421 |
| lfp_sony_murata | lab | 19 | 100% | 137 | 100% | 291 |
| naumann_lfp | field | 30 | 100% | 207 | 100% | -458 |
| naumann_lfp | lab | 24 | 100% | 184 | 100% | -215 |
| naumann_lfp | pack | 34 | 100% | 222 | 100% | -597 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | households better off |
|---|---|---|---|
| C5 - C3b (H6) | 23 | 15 to 31 | 100% |
| C5 - C1 | 177 | -10 to 331 | 100% |
| C3b - C1 | 156 | -31 to 306 | 100% |
| C1d - C1 | 177 | 77 to 255 | 100% |

Share of C*'s gain over C1: C5 66%, C3b 55%, C1d 69%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 743.29 | 0.00 | 4,201.67 | 927.24 | 200.56 | 0.54 | 1.90 | 0.73 | 1,329.02 | -629.31 |
| C3b | 769.36 | 616.02 | 4,814.84 | 1,567.61 | 184.71 | 0.39 | 1.74 | 0.69 | 1,216.50 | -481.76 |
| C5 | 758.84 | 612.83 | 4,853.39 | 1,601.82 | 180.90 | 0.36 | 1.69 | 0.69 | 1,185.21 | -459.49 |
| C1d | 723.85 | 0.00 | 4,238.30 | 976.65 | 190.32 | 0.42 | 1.68 | 0.70 | 1,178.56 | -449.64 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 23 | 100% | 112 | 100% | -590 |
| lfp_250ah | lab | 5 | 100% | 73 | 100% | 205 |
| lfp_sony_murata | field | 35 | 100% | 124 | 100% | -648 |
| lfp_sony_murata | lab | 16 | 100% | 99 | 100% | 70 |
| naumann_lfp | field | 30 | 100% | 210 | 100% | -709 |
| naumann_lfp | lab | 23 | 100% | 177 | 100% | -459 |
| naumann_lfp | pack | 34 | 100% | 228 | 100% | -862 |


## Development run (results/c5_dev)

# C5, development run

Households: h06, h05, h33, h22, h73, h48, h67, h32, h64, h21

            net gain over C1, median  households better off  share of C*'s gain  vs D0, median  battery_export_kwh  import_kwh     efc  mean_soc  fade  calendar_share  ageing_cost_pln  bill gain over C1  ageing saved vs C1
controller                                                                                                                                                                                                                    
C1d                            176.0                    1.0                0.43         -156.0                0.00     1304.04  180.90      0.38  1.63            0.71          1140.71               74.0               107.0
Cstar_head                     415.0                    1.0                1.00           53.0              687.63     1599.70  221.27      0.33  1.75            0.66          1222.99              373.0                23.0
D0                             308.0                    1.0                0.85            0.0              342.99     1843.60  159.76      0.35  1.62            0.71          1134.22              177.0               119.0
D1                             318.0                    1.0                0.88           12.0              341.33     1884.94  155.80      0.32  1.58            0.70          1105.26              160.0               147.0
D1h                            315.0                    1.0                0.87            9.0              343.20     1864.76  157.77      0.33  1.60            0.70          1116.54              169.0               136.0
D2                             322.0                    1.0                0.82           35.0              341.03     1964.06  148.65      0.28  1.50            0.70          1048.67              111.0               200.0
