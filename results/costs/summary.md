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
| C1 | 1.5 | low | no | 74 | 0 | 0% | - |
| C1 | 1 | low | yes | 74 | 0 | 5% | 15 |
| C1 | 1.5 | low | yes | 74 | 0 | 0% | - |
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
| C3b | 1 | low | yes | 25 | 596 | 68% | 12.5 |
| C3b | 1.5 | low | yes | 25 | 0 | 0% | - |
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
| C1 G11 | 1 | -5,866 (0%) | -3,876 (0%) | -18,866 (0%) | -12,976 (0%) | -28,866 (0%) | -21,576 (0%) |
| C1 G11 | 1.5 | -6,216 (0%) | -5,774 (0%) | -19,216 (0%) | -18,774 (0%) | -29,216 (0%) | -28,774 (0%) |
| C3b G11 | 1 | -4,242 (0%) | -2,448 (4%) | -17,242 (0%) | -11,573 (0%) | -27,242 (0%) | -20,173 (0%) |
| C3b G11 | 1.5 | -5,862 (0%) | -5,452 (0%) | -18,862 (0%) | -18,452 (0%) | -28,862 (0%) | -28,452 (0%) |
| C3b-g G12 | 1 | -2,445 (8%) | -638 (32%) | -15,445 (0%) | -10,112 (0%) | -25,445 (0%) | -18,845 (0%) |
| C3b-g G12 | 1.5 | -3,946 (0%) | -3,381 (0%) | -16,946 (0%) | -15,918 (0%) | -26,946 (0%) | -25,918 (0%) |
| C3b G11, low wear | 1 | -4,241 (0%) | -2,445 (4%) | -17,241 (0%) | -11,572 (0%) | -27,241 (0%) | -20,172 (0%) |
| C3b G11, low wear | 1.5 | -5,856 (0%) | -5,446 (0%) | -18,856 (0%) | -18,446 (0%) | -28,856 (0%) | -28,446 (0%) |
| C3b-g G12, low wear | 1 | -2,401 (8%) | -596 (32%) | -15,401 (0%) | -10,121 (0%) | -25,401 (0%) | -18,786 (0%) |
| C3b-g G12, low wear | 1.5 | -3,932 (0%) | -3,382 (0%) | -16,932 (0%) | -15,913 (0%) | -26,932 (0%) | -25,913 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,559 PLN, PV 1.5: -16,503 PLN - negative, H5 holds.

## Finance sensitivities, 10 kWh (median NPV, PLN)

| variant | option | PV | median cost | median cost +PME2 | low cost +PME2 |
|---|---|---|---|---|---|
| central | C1 G11 | 1 | -18,866 | -12,976 | -3,876 |
| central | C1 G11 | 1.5 | -19,216 | -18,774 | -5,774 |
| central | C3b-g G12 | 1 | -15,445 | -10,112 | -638 |
| central | C3b-g G12 | 1.5 | -16,946 | -15,918 | -3,381 |
| discount 3 % | C1 G11 | 1 | -18,547 | -12,728 | -3,628 |
| discount 3 % | C1 G11 | 1.5 | -18,933 | -18,447 | -5,447 |
| discount 3 % | C3b-g G12 | 1 | -14,777 | -9,532 | 82 |
| discount 3 % | C3b-g G12 | 1.5 | -16,432 | -15,299 | -3,082 |
| discount 8 % | C1 G11 | 1 | -19,266 | -13,286 | -4,186 |
| discount 8 % | C1 G11 | 1.5 | -19,570 | -19,185 | -6,185 |
| discount 8 % | C3b-g G12 | 1 | -16,283 | -10,906 | -1,427 |
| discount 8 % | C3b-g G12 | 1.5 | -17,591 | -16,695 | -3,834 |
| 15 years | C1 G11 | 1 | -19,756 | -13,634 | -3,651 |
| 15 years | C1 G11 | 1.5 | -21,524 | -21,427 | -6,749 |
| 15 years | C3b-g G12 | 1 | -13,574 | -8,363 | 1,153 |
| 15 years | C3b-g G12 | 1.5 | -16,928 | -16,818 | -2,694 |
| replacement at 70 % | C1 G11 | 1 | -18,866 | -12,976 | -3,876 |
| replacement at 70 % | C1 G11 | 1.5 | -19,216 | -18,774 | -5,774 |
| replacement at 70 % | C3b-g G12 | 1 | -15,445 | -10,112 | -638 |
| replacement at 70 % | C3b-g G12 | 1.5 | -16,946 | -15,918 | -3,381 |
| price decline 0 % | C1 G11 | 1 | -18,866 | -12,976 | -3,876 |
| price decline 0 % | C1 G11 | 1.5 | -19,216 | -18,774 | -5,774 |
| price decline 0 % | C3b-g G12 | 1 | -15,445 | -10,112 | -638 |
| price decline 0 % | C3b-g G12 | 1.5 | -16,946 | -15,918 | -3,381 |
| price decline 6 % | C1 G11 | 1 | -18,866 | -12,976 | -3,876 |
| price decline 6 % | C1 G11 | 1.5 | -19,216 | -18,774 | -5,774 |
| price decline 6 % | C3b-g G12 | 1 | -15,445 | -10,112 | -638 |
| price decline 6 % | C3b-g G12 | 1.5 | -16,946 | -15,918 | -3,381 |
| residual value | C1 G11 | 1 | -18,232 | -11,953 | -3,436 |
| residual value | C1 G11 | 1.5 | -18,868 | -18,626 | -5,700 |
| residual value | C3b-g G12 | 1 | -14,351 | -8,778 | -25 |
| residual value | C3b-g G12 | 1.5 | -16,014 | -15,599 | -2,742 |

## Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 113 | 207 | 0 | 0 |
| C1 G11 | 1.5 | 78 | 93 | 0 | 0 |
| C3b G11 | 1 | 276 | 400 | 0 | 0 |
| C3b G11 | 1.5 | 114 | 131 | 0 | 0 |
| C3b-g G12 | 1 | 456 | 627 | 0 | 27 |
| C3b-g G12 | 1.5 | 305 | 333 | 0 | 0 |
| C3b G11, low wear | 1 | 276 | 400 | 0 | 0 |
| C3b G11, low wear | 1.5 | 114 | 132 | 0 | 0 |
| C3b-g G12, low wear | 1 | 460 | 635 | 0 | 35 |
| C3b-g G12, low wear | 1.5 | 307 | 333 | 0 | 0 |
