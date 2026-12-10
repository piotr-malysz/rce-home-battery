# Cost scenarios

Design registered in PLAN.md ("Cost scenarios, design") before the run. Installed cost F + v K (gross PLN): low F 2 000,
v 700; median F 8 000, v 1 400; high F 8 000, v 2 400 (10 kWh: 9 000 / 22 000 / 32 000). Central finance: 5 % real,
10 years, battery replaced below 80 % state of health at v falling 3 % a year, no residual value. PME2 as before.
Headline ageing. NPV medians over households (PLN); "pays" = share of households with a positive NPV.

## Best capacity, G11, against no battery on G11 (H3 sweeps, fade valued)

| controller | PV | cost | PME2 | households | NPV at K* | any battery pays | K* when it pays |
|---|---|---|---|---|---|---|---|
| C1 | 1 | low | no | 74 | 0 | 0% | - |
| C1 | 1.5 | low | no | 74 | 0 | 0% | - |
| C1 | 1 | low | yes | 74 | 0 | 11% | 11.25 |
| C1 | 1.5 | low | yes | 74 | 0 | 20% | 10 |
| C1 | 1 | median | no | 74 | 0 | 0% | - |
| C1 | 1.5 | median | no | 74 | 0 | 0% | - |
| C1 | 1 | median | yes | 74 | 0 | 0% | - |
| C1 | 1.5 | median | yes | 74 | 0 | 0% | - |
| C1 | 1 | high | no | 74 | 0 | 0% | - |
| C1 | 1.5 | high | no | 74 | 0 | 0% | - |
| C1 | 1 | high | yes | 74 | 0 | 0% | - |
| C1 | 1.5 | high | yes | 74 | 0 | 0% | - |
| C3b | 1 | low | no | 25 | 0 | 8% | 6.25 |
| C3b | 1.5 | low | no | 25 | 0 | 0% | - |
| C3b | 1 | low | yes | 25 | 1,049 | 76% | 10 |
| C3b | 1.5 | low | yes | 25 | 0 | 20% | 10 |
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
| C1 G11 | 1 | -5,922 (0%) | -3,222 (0%) | -18,922 (0%) | -12,322 (0%) | -28,922 (0%) | -20,922 (0%) |
| C1 G11 | 1.5 | -6,281 (0%) | -3,581 (0%) | -19,281 (0%) | -12,681 (0%) | -29,281 (0%) | -21,281 (0%) |
| C3b G11 | 1 | -4,073 (0%) | -1,373 (8%) | -17,073 (0%) | -10,473 (0%) | -27,073 (0%) | -19,073 (0%) |
| C3b G11 | 1.5 | -5,789 (0%) | -3,089 (0%) | -18,789 (0%) | -12,189 (0%) | -28,789 (0%) | -20,789 (0%) |
| C3b-g G12 | 1 | -2,665 (8%) | 35 (52%) | -15,665 (0%) | -9,065 (0%) | -25,665 (0%) | -17,665 (0%) |
| C3b-g G12 | 1.5 | -4,030 (0%) | -1,330 (16%) | -17,030 (0%) | -10,430 (0%) | -27,030 (0%) | -19,030 (0%) |
| C3b G11, low wear | 1 | -4,172 (0%) | -1,472 (8%) | -17,172 (0%) | -10,572 (0%) | -27,172 (0%) | -19,172 (0%) |
| C3b G11, low wear | 1.5 | -5,961 (0%) | -3,261 (0%) | -18,961 (0%) | -12,361 (0%) | -28,961 (0%) | -20,961 (0%) |
| C3b-g G12, low wear | 1 | -2,597 (8%) | 103 (56%) | -15,597 (0%) | -8,997 (0%) | -25,597 (0%) | -17,597 (0%) |
| C3b-g G12, low wear | 1.5 | -4,014 (0%) | -1,314 (16%) | -17,014 (0%) | -10,414 (0%) | -27,014 (0%) | -19,014 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,669 PLN, PV 1.5: -16,546 PLN - negative, H5 holds.

## Finance sensitivities, 10 kWh (median NPV, PLN)

| variant | option | PV | median cost | median cost +PME2 | low cost +PME2 |
|---|---|---|---|---|---|
| central | C1 G11 | 1 | -18,922 | -12,322 | -3,222 |
| central | C1 G11 | 1.5 | -19,281 | -12,681 | -3,581 |
| central | C3b-g G12 | 1 | -15,665 | -9,065 | 35 |
| central | C3b-g G12 | 1.5 | -17,030 | -10,430 | -1,330 |
| discount 3 % | C1 G11 | 1 | -18,609 | -12,009 | -2,909 |
| discount 3 % | C1 G11 | 1.5 | -19,004 | -12,404 | -3,304 |
| discount 3 % | C3b-g G12 | 1 | -15,019 | -8,419 | 681 |
| discount 3 % | C3b-g G12 | 1.5 | -16,524 | -9,924 | -824 |
| discount 8 % | C1 G11 | 1 | -19,316 | -12,716 | -3,616 |
| discount 8 % | C1 G11 | 1.5 | -19,627 | -13,027 | -3,927 |
| discount 8 % | C3b-g G12 | 1 | -16,475 | -9,875 | -775 |
| discount 8 % | C3b-g G12 | 1.5 | -17,664 | -11,064 | -1,964 |
| 15 years | C1 G11 | 1 | -22,831 | -16,231 | -4,679 |
| 15 years | C1 G11 | 1.5 | -23,713 | -17,113 | -5,438 |
| 15 years | C3b-g G12 | 1 | -15,306 | -8,706 | 1,313 |
| 15 years | C3b-g G12 | 1.5 | -19,224 | -12,624 | -1,187 |
| replacement at 70 % | C1 G11 | 1 | -18,922 | -12,322 | -3,222 |
| replacement at 70 % | C1 G11 | 1.5 | -19,281 | -12,681 | -3,581 |
| replacement at 70 % | C3b-g G12 | 1 | -15,665 | -9,065 | 35 |
| replacement at 70 % | C3b-g G12 | 1.5 | -17,030 | -10,430 | -1,330 |
| price decline 0 % | C1 G11 | 1 | -18,922 | -12,322 | -3,222 |
| price decline 0 % | C1 G11 | 1.5 | -19,281 | -12,681 | -3,581 |
| price decline 0 % | C3b-g G12 | 1 | -15,665 | -9,065 | 35 |
| price decline 0 % | C3b-g G12 | 1.5 | -17,030 | -10,430 | -1,330 |
| price decline 6 % | C1 G11 | 1 | -18,922 | -12,322 | -3,222 |
| price decline 6 % | C1 G11 | 1.5 | -19,281 | -12,681 | -3,581 |
| price decline 6 % | C3b-g G12 | 1 | -15,665 | -9,065 | 35 |
| price decline 6 % | C3b-g G12 | 1.5 | -17,030 | -10,430 | -1,330 |
| residual value | C1 G11 | 1 | -18,307 | -11,707 | -2,874 |
| residual value | C1 G11 | 1.5 | -18,924 | -12,324 | -3,422 |
| residual value | C3b-g G12 | 1 | -14,520 | -7,920 | 575 |
| residual value | C3b-g G12 | 1.5 | -16,081 | -9,481 | -860 |

## Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 108 | 240 | 0 | 0 |
| C1 G11 | 1.5 | 72 | 188 | 0 | 0 |
| C3b G11 | 1 | 293 | 504 | 0 | 0 |
| C3b G11 | 1.5 | 121 | 259 | 0 | 0 |
| C3b-g G12 | 1 | 434 | 705 | 0 | 105 |
| C3b-g G12 | 1.5 | 297 | 510 | 0 | 0 |
| C3b G11, low wear | 1 | 283 | 490 | 0 | 0 |
| C3b G11, low wear | 1.5 | 104 | 234 | 0 | 0 |
| C3b-g G12, low wear | 1 | 440 | 715 | 0 | 115 |
| C3b-g G12, low wear | 1.5 | 299 | 512 | 0 | 0 |
