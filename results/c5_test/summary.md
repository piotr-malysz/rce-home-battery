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
| C5 - C3b (H6) | 27 | 14 to 42 | 92% |
| C5 - C1 | 296 | 125 to 558 | 100% |
| C3b - C1 | 272 | 102 to 532 | 100% |
| C1d - C1 | 181 | 159 to 204 | 100% |

Share of C*'s gain over C1: C5 94%, C3b 87%, C1d 46%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 840.00 | 0.00 | 1,833.39 | 1,187.18 | 185.41 | 0.48 | 1.78 | 0.73 | 1,245.73 | -432.24 |
| C3b | 1,022.14 | 897.44 | 2,497.38 | 1,875.10 | 192.08 | 0.31 | 1.68 | 0.67 | 1,172.84 | -168.10 |
| C5 | 1,026.09 | 870.65 | 2,483.24 | 1,868.52 | 190.81 | 0.28 | 1.63 | 0.66 | 1,144.20 | -136.47 |
| C1d | 911.01 | 0.00 | 1,867.90 | 1,230.29 | 179.60 | 0.40 | 1.63 | 0.71 | 1,141.78 | -245.21 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 24 | 92% | 136 | 100% | -317 |
| lfp_250ah | lab | 10 | 84% | 112 | 96% | 494 |
| lfp_sony_murata | field | 39 | 92% | 153 | 100% | -358 |
| lfp_sony_murata | lab | 23 | 92% | 132 | 100% | 397 |
| naumann_lfp | field | 34 | 100% | 202 | 100% | -385 |
| naumann_lfp | lab | 27 | 92% | 181 | 100% | -136 |
| naumann_lfp | pack | 38 | 100% | 220 | 100% | -527 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | households better off |
|---|---|---|---|
| C5 - C3b (H6) | 31 | 18 to 42 | 100% |
| C5 - C1 | 154 | 7 to 322 | 100% |
| C3b - C1 | 124 | -21 to 288 | 100% |
| C1d - C1 | 159 | 65 to 205 | 100% |

Share of C*'s gain over C1: C5 78%, C3b 70%, C1d 58%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 870.25 | 0.00 | 4,201.65 | 927.22 | 200.56 | 0.54 | 1.90 | 0.73 | 1,329.02 | -507.27 |
| C3b | 888.59 | 583.01 | 4,614.21 | 1,460.94 | 192.82 | 0.35 | 1.72 | 0.67 | 1,206.51 | -305.40 |
| C5 | 885.22 | 554.97 | 4,628.22 | 1,452.88 | 189.58 | 0.31 | 1.68 | 0.67 | 1,174.10 | -270.89 |
| C1d | 896.64 | 0.00 | 4,233.71 | 974.30 | 190.32 | 0.42 | 1.68 | 0.70 | 1,178.56 | -289.52 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 30 | 100% | 96 | 100% | -466 |
| lfp_250ah | lab | 11 | 100% | 51 | 88% | 360 |
| lfp_sony_murata | field | 44 | 100% | 103 | 100% | -486 |
| lfp_sony_murata | lab | 25 | 100% | 84 | 100% | 252 |
| naumann_lfp | field | 38 | 100% | 188 | 100% | -514 |
| naumann_lfp | lab | 31 | 100% | 159 | 100% | -271 |
| naumann_lfp | pack | 42 | 100% | 204 | 100% | -652 |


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
