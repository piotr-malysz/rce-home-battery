# Cost scenarios

Design registered in PLAN.md ("Cost scenarios, design") before the run. Installed cost F + v K (gross PLN): low F 2 000,
v 700; median F 8 000, v 1 400; high F 8 000, v 2 400 (10 kWh: 9 000 / 22 000 / 32 000). Central finance: 5 % real,
10 years, battery replaced below 80 % state of health at v falling 3 % a year, no residual value (the 15-year variant
credits it). PME2: 30 % of cost, at most 800 PLN/kWh and 16 000 PLN, only from 10 kWh and 2 kWh per kWp.
Headline ageing. NPV medians over households (PLN); "pays" = share of households with a positive NPV.

## Best capacity, G11, against no battery on G11 (H3 sweeps, fade valued)

| controller | PV | cost | PME2 | households | NPV at K* | any battery pays | K* when it pays |
|---|---|---|---|---|---|---|---|
| C1 | 1 | low | no | 74 | 0 | 0% | - |
| C1 | 1.5 | low | no | 74 | 0 | 7% | 7.5 |
| C1 | 1 | low | yes | 74 | 0 | 30% | 10 |
| C1 | 1.5 | low | yes | 74 | 0 | 9% | 7.5 |
| C1 | 1 | median | no | 74 | 0 | 0% | - |
| C1 | 1.5 | median | no | 74 | 0 | 0% | - |
| C1 | 1 | median | yes | 74 | 0 | 0% | - |
| C1 | 1.5 | median | yes | 74 | 0 | 0% | - |
| C1 | 1 | high | no | 74 | 0 | 0% | - |
| C1 | 1.5 | high | no | 74 | 0 | 0% | - |
| C1 | 1 | high | yes | 74 | 0 | 0% | - |
| C1 | 1.5 | high | yes | 74 | 0 | 0% | - |
| C3b | 1 | low | no | 25 | 0 | 32% | 5 |
| C3b | 1.5 | low | no | 25 | 0 | 28% | 5 |
| C3b | 1 | low | yes | 25 | 1,105 | 80% | 10 |
| C3b | 1.5 | low | yes | 25 | 0 | 28% | 5 |
| C3b | 1 | median | no | 25 | 0 | 0% | - |
| C3b | 1.5 | median | no | 25 | 0 | 0% | - |
| C3b | 1 | median | yes | 25 | 0 | 0% | - |
| C3b | 1.5 | median | yes | 25 | 0 | 0% | - |
| C3b | 1 | high | no | 25 | 0 | 0% | - |
| C3b | 1.5 | high | no | 25 | 0 | 0% | - |
| C3b | 1 | high | yes | 25 | 0 | 0% | - |
| C3b | 1.5 | high | yes | 25 | 0 | 0% | - |


## 10 kWh on the test sample, against the cheapest tariff without a battery (fade proportional)

Median NPV (share of households for which it pays):

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,390 (0%) | -3,226 (0%) | -18,390 (0%) | -12,326 (0%) | -28,390 (0%) | -20,926 (0%) |
| C1 G11 | 1.5 | -5,406 (0%) | -5,228 (0%) | -18,406 (0%) | -18,228 (0%) | -28,406 (0%) | -28,228 (0%) |
| C3b G11 | 1 | -4,023 (0%) | -1,801 (8%) | -17,023 (0%) | -11,127 (0%) | -27,023 (0%) | -19,727 (0%) |
| C3b G11 | 1.5 | -5,198 (0%) | -4,956 (0%) | -18,198 (0%) | -17,956 (0%) | -28,198 (0%) | -27,956 (0%) |
| C3b-g G12 | 1 | -2,750 (12%) | -766 (20%) | -15,750 (0%) | -10,293 (0%) | -25,750 (0%) | -19,253 (0%) |
| C3b-g G12 | 1.5 | -3,425 (0%) | -2,772 (0%) | -16,425 (0%) | -15,305 (0%) | -26,425 (0%) | -25,305 (0%) |
| C3b G11, low wear | 1 | -4,015 (0%) | -1,795 (8%) | -17,015 (0%) | -11,123 (0%) | -27,015 (0%) | -19,723 (0%) |
| C3b G11, low wear | 1.5 | -5,191 (0%) | -4,954 (0%) | -18,191 (0%) | -17,954 (0%) | -28,191 (0%) | -27,954 (0%) |
| C3b-g G12, low wear | 1 | -2,708 (12%) | -667 (20%) | -15,708 (0%) | -10,304 (0%) | -25,708 (0%) | -19,231 (0%) |
| C3b-g G12, low wear | 1.5 | -3,419 (0%) | -2,766 (0%) | -16,419 (0%) | -15,297 (0%) | -26,419 (0%) | -25,297 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -15,988 PLN, PV 1.5: -15,496 PLN - negative, H5 holds.

## Finance sensitivities, 10 kWh (median NPV, PLN)

| variant | option | PV | median cost | median cost +PME2 | low cost +PME2 |
|---|---|---|---|---|---|
| central | C1 G11 | 1 | -18,390 | -12,326 | -3,226 |
| central | C1 G11 | 1.5 | -18,406 | -18,228 | -5,228 |
| central | C3b-g G12 | 1 | -15,750 | -10,293 | -766 |
| central | C3b-g G12 | 1.5 | -16,425 | -15,305 | -2,772 |
| discount 3 % | C1 G11 | 1 | -18,022 | -12,013 | -2,913 |
| discount 3 % | C1 G11 | 1.5 | -18,041 | -17,845 | -4,845 |
| discount 3 % | C3b-g G12 | 1 | -15,111 | -9,761 | 74 |
| discount 3 % | C3b-g G12 | 1.5 | -15,855 | -14,622 | -2,138 |
| discount 8 % | C1 G11 | 1 | -18,852 | -12,719 | -3,619 |
| discount 8 % | C1 G11 | 1.5 | -18,865 | -18,709 | -5,709 |
| discount 8 % | C3b-g G12 | 1 | -16,550 | -11,263 | -1,499 |
| discount 8 % | C3b-g G12 | 1.5 | -17,140 | -16,160 | -3,353 |
| 15 years | C1 G11 | 1 | -19,033 | -12,886 | -2,976 |
| 15 years | C1 G11 | 1.5 | -20,331 | -20,293 | -5,615 |
| 15 years | C3b-g G12 | 1 | -13,840 | -8,836 | 1,145 |
| 15 years | C3b-g G12 | 1.5 | -15,528 | -15,330 | -1,535 |
| replacement at 70 % | C1 G11 | 1 | -18,390 | -12,326 | -3,226 |
| replacement at 70 % | C1 G11 | 1.5 | -18,406 | -18,228 | -5,228 |
| replacement at 70 % | C3b-g G12 | 1 | -15,750 | -10,293 | -766 |
| replacement at 70 % | C3b-g G12 | 1.5 | -16,425 | -15,305 | -2,772 |
| price decline 0 % | C1 G11 | 1 | -18,390 | -12,326 | -3,226 |
| price decline 0 % | C1 G11 | 1.5 | -18,406 | -18,228 | -5,228 |
| price decline 0 % | C3b-g G12 | 1 | -15,750 | -10,293 | -766 |
| price decline 0 % | C3b-g G12 | 1.5 | -16,425 | -15,305 | -2,772 |
| price decline 6 % | C1 G11 | 1 | -18,390 | -12,326 | -3,226 |
| price decline 6 % | C1 G11 | 1.5 | -18,406 | -18,228 | -5,228 |
| price decline 6 % | C3b-g G12 | 1 | -15,750 | -10,293 | -766 |
| price decline 6 % | C3b-g G12 | 1.5 | -16,425 | -15,305 | -2,772 |
| residual value | C1 G11 | 1 | -17,561 | -11,361 | -2,743 |
| residual value | C1 G11 | 1.5 | -18,052 | -17,802 | -5,040 |
| residual value | C3b-g G12 | 1 | -14,611 | -9,111 | -142 |
| residual value | C3b-g G12 | 1.5 | -15,318 | -14,753 | -2,246 |

## Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 161 | 285 | 0 | 0 |
| C1 G11 | 1.5 | 159 | 167 | 0 | 0 |
| C3b G11 | 1 | 298 | 469 | 0 | 0 |
| C3b G11 | 1.5 | 180 | 195 | 0 | 0 |
| C3b-g G12 | 1 | 425 | 623 | 0 | 23 |
| C3b-g G12 | 1.5 | 357 | 417 | 0 | 0 |
| C3b G11, low wear | 1 | 298 | 470 | 0 | 0 |
| C3b G11, low wear | 1.5 | 181 | 196 | 0 | 0 |
| C3b-g G12, low wear | 1 | 429 | 633 | 0 | 33 |
| C3b-g G12, low wear | 1.5 | 358 | 418 | 0 | 0 |
