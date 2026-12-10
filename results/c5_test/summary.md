# C5 and C1d on the test period (scored once): H6

C5 = C3b with the calendar ageing cost of holding energy in the plan (calendar_scale=1.0); chosen on the development run
(results/c5_dev) by the rule registered in PLAN.md. C1d = C1 with forecast-based delayed charging (safety 0.8).
Run once on the stage 2 test sample (25 households, 2025-12-01 to 2026-11-30), median device, headline
ageing (naumann_lfp, lab); C1 and C3b rerun alongside for the weekly series; C* from stage 1.
Intervals: weekly block bootstrap, 53 one-week blocks drawn jointly for all households, 2 000 replicates, interval
of the median over households. **H6:** C5 earns more net value than C3b after headline ageing.

## PV 1 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | households better off |
|---|---|---|---|
| C5 - C3b (H6) | 14 | 9 to 20 | 96% |
| C5 - C1 | 359 | 103 to 644 | 100% |
| C3b - C1 | 347 | 91 to 629 | 100% |
| C1d - C1 | 183 | 162 to 222 | 100% |

Share of C*'s gain over C1: C5 91%, C3b 89%, C1d 46%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 739.05 | 0.00 | 1,848.62 | 1,203.94 | 185.38 | 0.48 | 1.78 | 0.73 | 1,245.61 | -537.27 |
| C3b | 982.17 | 729.17 | 2,621.55 | 1,976.54 | 169.94 | 0.35 | 1.65 | 0.69 | 1,154.96 | -166.43 |
| C5 | 968.28 | 724.79 | 2,651.41 | 2,009.51 | 166.32 | 0.32 | 1.61 | 0.69 | 1,130.02 | -151.33 |
| C1d | 804.36 | 0.00 | 1,888.31 | 1,250.07 | 179.61 | 0.40 | 1.63 | 0.71 | 1,141.74 | -337.38 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 17 | 96% | 155 | 100% | -291 |
| lfp_250ah | lab | 1 | 68% | 114 | 100% | 483 |
| lfp_sony_murata | field | 25 | 96% | 164 | 100% | -352 |
| lfp_sony_murata | lab | 8 | 96% | 136 | 100% | 340 |
| naumann_lfp | field | 19 | 96% | 208 | 100% | -386 |
| naumann_lfp | lab | 14 | 96% | 183 | 100% | -151 |
| naumann_lfp | pack | 23 | 96% | 223 | 100% | -521 |

## PV 1.5 kWp per MWh of annual load

| difference | median, PLN/yr | 95 % interval | households better off |
|---|---|---|---|
| C5 - C3b (H6) | 18 | 10 to 25 | 100% |
| C5 - C1 | 231 | 70 to 386 | 100% |
| C3b - C1 | 213 | 53 to 368 | 100% |
| C1d - C1 | 177 | 54 to 276 | 100% |

Share of C*'s gain over C1: C5 79%, C3b 74%, C1d 70%.

Behaviour (median over households; headline ageing):

| controller | saving_pln | battery_export_kwh | export_kwh | import_kwh | efc_per_year | mean_soc | fade_pp_per_year | calendar_share | ageing_cost_pln | net_value_pln |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 737.84 | 0.00 | 4,224.35 | 952.41 | 200.55 | 0.54 | 1.90 | 0.73 | 1,328.95 | -635.92 |
| C3b | 799.96 | 229.32 | 4,643.13 | 1,368.21 | 177.33 | 0.38 | 1.69 | 0.70 | 1,185.11 | -425.32 |
| C5 | 784.67 | 229.33 | 4,698.74 | 1,415.16 | 172.26 | 0.34 | 1.64 | 0.70 | 1,151.30 | -404.84 |
| C1d | 714.39 | 0.00 | 4,264.63 | 1,004.50 | 190.31 | 0.42 | 1.68 | 0.70 | 1,178.71 | -457.80 |

Differences by ageing model and scenario (median over households, PLN/yr):

| model | scenario | C5 - C3b | C5 better off | C1d - C1 | C1d better off | C5 net value |
|---|---|---|---|---|---|---|
| lfp_250ah | field | 29 | 100% | 110 | 100% | -543 |
| lfp_250ah | lab | 3 | 96% | 74 | 100% | 241 |
| lfp_sony_murata | field | 37 | 100% | 122 | 100% | -581 |
| lfp_sony_murata | lab | 12 | 100% | 98 | 100% | 114 |
| naumann_lfp | field | 26 | 100% | 206 | 100% | -655 |
| naumann_lfp | lab | 18 | 100% | 177 | 100% | -405 |
| naumann_lfp | pack | 30 | 100% | 227 | 100% | -793 |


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
