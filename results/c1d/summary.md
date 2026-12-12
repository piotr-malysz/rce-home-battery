# C1d across capacity, tariffs and cost

Design registered in PLAN.md ("C1d across capacity, tariffs and cost, design") before the runs. C1d = C1 with
forecast-based delayed charging (safety 0.8), as tested in results/c5_test. Test period 2025-12-01 to 2026-11-30,
median device. Earlier results are unchanged; C1, C3b, C3b-g and C* below come from their own runs.

## Capacity sweep, G11 (H3 design, C1d added)

Median break-even battery price (PLN/kWh, the highest price at which some capacity has positive NPV), headline
ageing, 10 years, capex proportional to capacity as in H3. "all" = 74 households, "sample" = the 25 of the test sample.

| PV | controller | households | valued | valued +PME2 | proportional | proportional +PME2 |
|---|---|---|---|---|---|---|
| 1 | C1 | 74 | 680 | 810 | 680 | 755 |
| 1 | C1d | 74 | 740 | 890 | 740 | 850 |
| 1 | C1 | 25 | 680 | 780 | 670 | 740 |
| 1 | C1d | 25 | 690 | 870 | 690 | 810 |
| 1 | C3b | 25 | 1,100 | 1,110 | 1,060 | 1,060 |
| 1.5 | C1 | 74 | 910 | 910 | 880 | 880 |
| 1.5 | C1d | 74 | 855 | 855 | 860 | 860 |
| 1.5 | C1 | 25 | 860 | 860 | 850 | 850 |
| 1.5 | C1d | 25 | 840 | 840 | 830 | 830 |
| 1.5 | C3b | 25 | 1,140 | 1,140 | 1,100 | 1,100 |

Break-even under each ageing combination (fade valued, no subsidy, all households, median PLN/kWh):

| model | scenario | PV 1: C1 | PV 1: C1d | PV 1: C1d higher for | PV 1.5: C1 | PV 1.5: C1d | PV 1.5: C1d higher for |
|---|---|---|---|---|---|---|---|
| lfp_250ah | field | 590 | 685 | 100% | 630 | 670 | 64% |
| lfp_250ah | lab | 730 | 795 | 88% | 975 | 910 | 11% |
| lfp_sony_murata | field | 570 | 700 | 100% | 620 | 715 | 91% |
| lfp_sony_murata | lab | 725 | 785 | 88% | 970 | 910 | 12% |
| naumann_lfp | field | 485 | 720 | 100% | 615 | 830 | 100% |
| naumann_lfp | lab | 680 | 740 | 89% | 910 | 855 | 23% |
| naumann_lfp | pack | 450 | 505 | 95% | 600 | 585 | 62% |

Best capacity for C1d at market prices (headline ageing):

| price, PLN/kWh | PME2 | valuation | households with K* > 0 | median NPV at K* |
|---|---|---|---|---|
| 1,500 | no | valued | 0% | 0 |
| 1,500 | no | proportional | 0% | 0 |
| 1,500 | yes | valued | 0% | 0 |
| 1,500 | yes | proportional | 0% | 0 |
| 3,000 | no | valued | 0% | 0 |
| 3,000 | no | proportional | 0% | 0 |
| 3,000 | yes | valued | 0% | 0 |
| 3,000 | yes | proportional | 0% | 0 |

Saving and net gain by capacity, C1d against C1 (median over all households, PLN/yr; net = saving less the yearly
ageing cost, headline):

| PV | kWh | saving C1 | saving C1d | net gain C1d - C1 | better off | mean SoC C1 / C1d |
|---|---|---|---|---|---|---|
| 1 | 2.5 | 148 | 156 | 83 | 92% | 0.38 / 0.18 |
| 1 | 5 | 464 | 500 | 154 | 100% | 0.40 / 0.25 |
| 1 | 7.5 | 705 | 750 | 179 | 99% | 0.45 / 0.33 |
| 1 | 10 | 836 | 912 | 189 | 100% | 0.48 / 0.39 |
| 1 | 12.5 | 870 | 965 | 203 | 100% | 0.51 / 0.43 |
| 1 | 15 | 885 | 995 | 220 | 100% | 0.53 / 0.47 |
| 1 | 20 | 917 | 1,020 | 240 | 100% | 0.55 / 0.51 |
| 1.5 | 2.5 | 324 | 252 | 42 | 93% | 0.43 / 0.17 |
| 1.5 | 5 | 627 | 597 | 103 | 92% | 0.46 / 0.25 |
| 1.5 | 7.5 | 783 | 783 | 138 | 100% | 0.50 / 0.34 |
| 1.5 | 10 | 872 | 893 | 161 | 100% | 0.54 / 0.41 |
| 1.5 | 12.5 | 926 | 951 | 189 | 100% | 0.58 / 0.47 |
| 1.5 | 15 | 953 | 986 | 207 | 100% | 0.60 / 0.51 |
| 1.5 | 20 | 985 | 1,012 | 240 | 100% | 0.63 / 0.57 |


## Import tariffs with C1d

Design registered in PLAN.md ("Import tariffs G12 and dynamic, design") before the run. 25 households of the test
sample, 10 kWh / 5 kW, median device, headline ageing. G12: night zone 13-15 and 22-6, energy 0.7027 / 0.4665 and
distribution 0.4476 / 0.1425 PLN/kWh (day / night). Dynamic: (hourly day-ahead price + 0.087) x 1.23 with G12
distribution. C3b-g and C*-g may charge from the grid and may not export from the battery. "vs cheapest" compares
with the household's cheapest tariff without a battery, the battery's own value.

### PV 1 kWp per MWh

Without a battery (PLN/yr):

| tariff | bill, median | cheapest for |
|---|---|---|
| G11 | 1,672 | 0% |
| G12 | 1,447 | 100% |
| dynamic | 2,411 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,672 | 0 | -226 | - | 0 | 0 | - |
| G11 | C1 | 902 | 840 | 524 | -697 | 0 | 0 | 185 |
| G11 | C1d | 932 | 911 | 587 | -563 | 0 | 0 | 180 |
| G11 | C3b | 727 | 1,022 | 719 | -421 | 897 | 0 | 192 |
| G11 | Cstar_head | 597 | 1,106 | 877 | -391 | 989 | 0 | 232 |
| G12 | C0 | 1,447 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 845 | 628 | 628 | -623 | 0 | 0 | 185 |
| G12 | C1d | 815 | 721 | 721 | -434 | 0 | 0 | 180 |
| G12 | C3b | 504 | 951 | 951 | -247 | 1,132 | 0 | 207 |
| G12 | C3b-g | 555 | 905 | 905 | -239 | 0 | 876 | 199 |
| G12 | Cstar_head | 423 | 1,106 | 1,106 | -144 | 1,513 | 0 | 239 |
| G12 | Cstar-g | 440 | 1,012 | 1,012 | -124 | 0 | 960 | 214 |
| dynamic | C0 | 2,411 | 0 | -963 | - | 0 | 0 | - |
| dynamic | C1 | 1,283 | 1,209 | 278 | -963 | 0 | 0 | 185 |
| dynamic | C1d | 1,255 | 1,294 | 340 | -780 | 0 | 0 | 180 |
| dynamic | C3b | 1,222 | 1,349 | 343 | -716 | 0 | 0 | 155 |
| dynamic | C3b-g | 732 | 1,699 | 689 | -533 | 0 | 950 | 226 |
| dynamic | Cstar_head | 545 | 1,872 | 901 | -358 | 1,129 | 0 | 240 |
| dynamic | Cstar-g | 547 | 1,904 | 867 | -383 | 0 | 1,004 | 236 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 60%, G12 C3b 40%; median net gain of that best option
-204 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -421 | 490 | 660 |
| G12 | C3b-g | -239 | 620 | 820 |
| dynamic | C3b-g | -533 | 470 | 600 |

### PV 1.5 kWp per MWh

Without a battery (PLN/yr):

| tariff | bill, median | cheapest for |
|---|---|---|
| G11 | 1,272 | 0% |
| G12 | 951 | 100% |
| dynamic | 1,295 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,272 | 0 | -240 | - | 0 | 0 | - |
| G11 | C1 | 346 | 870 | 528 | -788 | 0 | 0 | 201 |
| G11 | C1d | 317 | 897 | 558 | -630 | 0 | 0 | 190 |
| G11 | C3b | 351 | 889 | 553 | -625 | 583 | 0 | 193 |
| G11 | Cstar_head | 113 | 1,129 | 787 | -516 | 973 | 0 | 261 |
| G12 | C0 | 951 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 277 | 632 | 632 | -708 | 0 | 0 | 201 |
| G12 | C1d | 264 | 640 | 640 | -542 | 0 | 0 | 190 |
| G12 | C3b | 167 | 783 | 783 | -441 | 789 | 0 | 204 |
| G12 | C3b-g | 118 | 806 | 806 | -363 | 0 | 675 | 202 |
| G12 | Cstar_head | -7 | 980 | 980 | -363 | 1,167 | 0 | 261 |
| G12 | Cstar-g | 31 | 937 | 937 | -255 | 0 | 746 | 221 |
| dynamic | C0 | 1,295 | 0 | -348 | - | 0 | 0 | - |
| dynamic | C1 | 363 | 930 | 528 | -780 | 0 | 0 | 201 |
| dynamic | C1d | 325 | 968 | 571 | -609 | 0 | 0 | 190 |
| dynamic | C3b | 325 | 989 | 638 | -537 | 0 | 0 | 174 |
| dynamic | C3b-g | 185 | 1,129 | 747 | -522 | 0 | 742 | 222 |
| dynamic | Cstar_head | 63 | 1,233 | 859 | -472 | 1,039 | 0 | 266 |
| dynamic | Cstar-g | 94 | 1,178 | 825 | -426 | 0 | 724 | 231 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 100%; median net gain of that best option
-363 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -625 | 380 | 390 |
| G12 | C3b-g | -363 | 550 | 610 |
| dynamic | C3b-g | -522 | 510 | 560 |


## Cost scenarios with C1d

Design registered in PLAN.md ("Cost scenarios, design") before the run. Installed cost F + v K (gross PLN): low F 2 000,
v 700; median F 8 000, v 1 400; high F 8 000, v 2 400 (10 kWh: 9 000 / 22 000 / 32 000). Central finance: 5 % real,
10 years, battery replaced below 80 % state of health at v falling 3 % a year, no residual value (the 15-year variant
credits it). PME2: 30 % of cost, at most 800 PLN/kWh and 16 000 PLN, only from 10 kWh and 2 kWh per kWp.
Headline ageing. NPV medians over households (PLN); "pays" = share of households with a positive NPV.

### Best capacity, G11, against no battery on G11 (H3 sweeps, fade valued)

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
| C1d | 1 | low | no | 74 | 0 | 0% | - |
| C1d | 1.5 | low | no | 74 | 0 | 4% | 7.5 |
| C1d | 1 | low | yes | 74 | 238 | 55% | 12.5 |
| C1d | 1.5 | low | yes | 74 | 0 | 12% | 15 |
| C1d | 1 | median | no | 74 | 0 | 0% | - |
| C1d | 1.5 | median | no | 74 | 0 | 0% | - |
| C1d | 1 | median | yes | 74 | 0 | 0% | - |
| C1d | 1.5 | median | yes | 74 | 0 | 0% | - |
| C1d | 1 | high | no | 74 | 0 | 0% | - |
| C1d | 1.5 | high | no | 74 | 0 | 0% | - |
| C1d | 1 | high | yes | 74 | 0 | 0% | - |
| C1d | 1.5 | high | yes | 74 | 0 | 0% | - |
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


### 10 kWh on the test sample, against the cheapest tariff without a battery (fade proportional)

Median NPV (share of households for which it pays):

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,390 (0%) | -3,226 (0%) | -18,390 (0%) | -12,326 (0%) | -28,390 (0%) | -20,926 (0%) |
| C1 G11 | 1.5 | -5,406 (0%) | -5,228 (0%) | -18,406 (0%) | -18,228 (0%) | -28,406 (0%) | -28,228 (0%) |
| C3b G11 | 1 | -4,023 (0%) | -1,801 (8%) | -17,023 (0%) | -11,127 (0%) | -27,023 (0%) | -19,727 (0%) |
| C3b G11 | 1.5 | -5,198 (0%) | -4,956 (0%) | -18,198 (0%) | -17,956 (0%) | -28,198 (0%) | -27,956 (0%) |
| C3b-g G12 | 1 | -2,750 (12%) | -766 (20%) | -15,750 (0%) | -10,293 (0%) | -25,750 (0%) | -19,253 (0%) |
| C3b-g G12 | 1.5 | -3,425 (0%) | -2,772 (0%) | -16,425 (0%) | -15,305 (0%) | -26,425 (0%) | -25,305 (0%) |
| C1d G11 | 1 | -4,941 (0%) | -2,817 (4%) | -17,941 (0%) | -11,917 (0%) | -27,941 (0%) | -20,517 (0%) |
| C1d G11 | 1.5 | -5,152 (0%) | -5,001 (0%) | -18,152 (0%) | -18,001 (0%) | -28,152 (0%) | -28,001 (0%) |
| C1d G12 | 1 | -4,009 (0%) | -2,385 (4%) | -17,009 (0%) | -11,485 (0%) | -27,009 (0%) | -20,085 (0%) |
| C1d G12 | 1.5 | -4,599 (0%) | -4,096 (0%) | -17,599 (0%) | -17,096 (0%) | -27,599 (0%) | -27,096 (0%) |
| C3b G11, low wear | 1 | -4,015 (0%) | -1,795 (8%) | -17,015 (0%) | -11,123 (0%) | -27,015 (0%) | -19,723 (0%) |
| C3b G11, low wear | 1.5 | -5,191 (0%) | -4,954 (0%) | -18,191 (0%) | -17,954 (0%) | -28,191 (0%) | -27,954 (0%) |
| C3b-g G12, low wear | 1 | -2,708 (12%) | -667 (20%) | -15,708 (0%) | -10,304 (0%) | -25,708 (0%) | -19,231 (0%) |
| C3b-g G12, low wear | 1.5 | -3,419 (0%) | -2,766 (0%) | -16,419 (0%) | -15,297 (0%) | -26,419 (0%) | -25,297 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -15,988 PLN, PV 1.5: -15,496 PLN - negative, H5 holds.

### Finance sensitivities, 10 kWh (median NPV, PLN)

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

### Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 161 | 285 | 0 | 0 |
| C1 G11 | 1.5 | 159 | 167 | 0 | 0 |
| C3b G11 | 1 | 298 | 469 | 0 | 0 |
| C3b G11 | 1.5 | 180 | 195 | 0 | 0 |
| C3b-g G12 | 1 | 425 | 623 | 0 | 23 |
| C3b-g G12 | 1.5 | 357 | 417 | 0 | 0 |
| C1d G11 | 1 | 206 | 322 | 0 | 0 |
| C1d G11 | 1.5 | 185 | 194 | 0 | 0 |
| C1d G12 | 1 | 299 | 414 | 0 | 0 |
| C1d G12 | 1.5 | 240 | 247 | 0 | 0 |
| C3b G11, low wear | 1 | 298 | 470 | 0 | 0 |
| C3b G11, low wear | 1.5 | 181 | 196 | 0 | 0 |
| C3b-g G12, low wear | 1 | 429 | 633 | 0 | 33 |
| C3b-g G12, low wear | 1.5 | 358 | 418 | 0 | 0 |

