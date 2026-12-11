# C1d across capacity, tariffs and cost

Design registered in PLAN.md ("C1d across capacity, tariffs and cost, design") before the runs. C1d = C1 with
forecast-based delayed charging (safety 0.8), as tested in results/c5_test. Test period 2025-12-01 to 2026-11-30,
median device. Earlier results are unchanged; C1, C3b, C3b-g and C* below come from their own runs.

## Capacity sweep, G11 (H3 design, C1d added)

Median break-even battery price (PLN/kWh, the highest price at which some capacity has positive NPV), headline
ageing, 10 years, capex proportional to capacity as in H3. "all" = 74 households, "sample" = the 25 of the test sample.

| PV | controller | households | valued | valued +PME2 | proportional | proportional +PME2 |
|---|---|---|---|---|---|---|
| 1 | C1 | 74 | 600 | 750 | 600 | 690 |
| 1 | C1d | 74 | 670 | 835 | 680 | 780 |
| 1 | C1 | 25 | 590 | 730 | 600 | 670 |
| 1 | C1d | 25 | 670 | 810 | 680 | 750 |
| 1 | C3b | 25 | 1,020 | 1,030 | 1,000 | 1,000 |
| 1.5 | C1 | 74 | 760 | 760 | 750 | 750 |
| 1.5 | C1d | 74 | 715 | 715 | 715 | 715 |
| 1.5 | C1 | 25 | 750 | 750 | 730 | 730 |
| 1.5 | C1d | 25 | 700 | 700 | 670 | 670 |
| 1.5 | C3b | 25 | 950 | 950 | 930 | 930 |

Break-even under each ageing combination (fade valued, no subsidy, all households, median PLN/kWh):

| model | scenario | PV 1: C1 | PV 1: C1d | PV 1: C1d higher for | PV 1.5: C1 | PV 1.5: C1d | PV 1.5: C1d higher for |
|---|---|---|---|---|---|---|---|
| lfp_250ah | field | 540 | 645 | 100% | 525 | 570 | 76% |
| lfp_250ah | lab | 650 | 725 | 96% | 830 | 760 | 14% |
| lfp_sony_murata | field | 520 | 640 | 100% | 520 | 620 | 89% |
| lfp_sony_murata | lab | 640 | 720 | 96% | 820 | 760 | 15% |
| naumann_lfp | field | 440 | 660 | 100% | 520 | 700 | 100% |
| naumann_lfp | lab | 600 | 670 | 96% | 760 | 715 | 19% |
| naumann_lfp | pack | 400 | 460 | 100% | 505 | 530 | 51% |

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
| 1 | 2.5 | 148 | 157 | 78 | 100% | 0.38 / 0.18 |
| 1 | 5 | 434 | 477 | 148 | 100% | 0.40 / 0.25 |
| 1 | 7.5 | 643 | 714 | 182 | 100% | 0.45 / 0.33 |
| 1 | 10 | 745 | 834 | 200 | 100% | 0.48 / 0.39 |
| 1 | 12.5 | 781 | 889 | 209 | 100% | 0.51 / 0.43 |
| 1 | 15 | 800 | 923 | 223 | 100% | 0.53 / 0.47 |
| 1 | 20 | 827 | 951 | 244 | 100% | 0.55 / 0.51 |
| 1.5 | 2.5 | 280 | 230 | 39 | 93% | 0.43 / 0.17 |
| 1.5 | 5 | 530 | 513 | 109 | 100% | 0.46 / 0.25 |
| 1.5 | 7.5 | 671 | 676 | 148 | 100% | 0.50 / 0.34 |
| 1.5 | 10 | 748 | 775 | 169 | 100% | 0.54 / 0.41 |
| 1.5 | 12.5 | 793 | 827 | 187 | 100% | 0.58 / 0.47 |
| 1.5 | 15 | 813 | 847 | 208 | 100% | 0.60 / 0.51 |
| 1.5 | 20 | 831 | 875 | 242 | 100% | 0.63 / 0.57 |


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
| G11 | 1,442 | 0% |
| G12 | 1,218 | 100% |
| dynamic | 2,185 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,442 | 0 | -226 | - | 0 | 0 | - |
| G11 | C1 | 752 | 747 | 457 | -789 | 0 | 0 | 185 |
| G11 | C1d | 677 | 833 | 540 | -598 | 0 | 0 | 180 |
| G11 | C3b | 506 | 949 | 688 | -483 | 1,086 | 0 | 179 |
| G11 | Cstar_head | 328 | 1,133 | 888 | -361 | 1,322 | 0 | 236 |
| G12 | C0 | 1,218 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 680 | 535 | 535 | -710 | 0 | 0 | 185 |
| G12 | C1d | 560 | 632 | 632 | -515 | 0 | 0 | 180 |
| G12 | C3b | 366 | 893 | 893 | -386 | 1,519 | 0 | 198 |
| G12 | C3b-g | 265 | 958 | 958 | -205 | 0 | 870 | 201 |
| G12 | Cstar_head | 141 | 1,097 | 1,097 | -169 | 1,564 | 0 | 239 |
| G12 | Cstar-g | 165 | 1,073 | 1,073 | -84 | 0 | 915 | 214 |
| dynamic | C0 | 2,185 | 0 | -968 | - | 0 | 0 | - |
| dynamic | C1 | 1,109 | 1,156 | 192 | -1,042 | 0 | 0 | 185 |
| dynamic | C1d | 1,000 | 1,263 | 254 | -866 | 0 | 0 | 180 |
| dynamic | C3b | 921 | 1,375 | 370 | -719 | 36 | 0 | 158 |
| dynamic | C3b-g | 472 | 1,725 | 717 | -533 | 0 | 944 | 228 |
| dynamic | Cstar_head | 289 | 1,922 | 919 | -360 | 1,117 | 0 | 239 |
| dynamic | Cstar-g | 292 | 1,890 | 886 | -407 | 0 | 1,008 | 236 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 100%; median net gain of that best option
-205 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -483 | 470 | 590 |
| G12 | C3b-g | -205 | 650 | 820 |
| dynamic | C3b-g | -533 | 490 | 630 |

### PV 1.5 kWp per MWh

Without a battery (PLN/yr):

| tariff | bill, median | cheapest for |
|---|---|---|
| G11 | 959 | 0% |
| G12 | 645 | 100% |
| dynamic | 1,022 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 959 | 0 | -242 | - | 0 | 0 | - |
| G11 | C1 | 195 | 743 | 412 | -897 | 0 | 0 | 201 |
| G11 | C1d | 154 | 724 | 448 | -723 | 0 | 0 | 190 |
| G11 | C3b | 159 | 769 | 456 | -742 | 616 | 0 | 185 |
| G11 | Cstar_head | -63 | 972 | 672 | -631 | 960 | 0 | 265 |
| G12 | C0 | 645 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 137 | 510 | 510 | -829 | 0 | 0 | 201 |
| G12 | C1d | 99 | 565 | 565 | -623 | 0 | 0 | 190 |
| G12 | C3b | 30 | 635 | 635 | -654 | 1,055 | 0 | 202 |
| G12 | C3b-g | -104 | 742 | 742 | -459 | 0 | 648 | 206 |
| G12 | Cstar_head | -230 | 881 | 881 | -467 | 1,285 | 0 | 266 |
| G12 | Cstar-g | -142 | 817 | 817 | -397 | 0 | 676 | 223 |
| dynamic | C0 | 1,022 | 0 | -382 | - | 0 | 0 | - |
| dynamic | C1 | 203 | 826 | 424 | -901 | 0 | 0 | 201 |
| dynamic | C1d | 168 | 868 | 450 | -729 | 0 | 0 | 190 |
| dynamic | C3b | 126 | 939 | 515 | -665 | 33 | 0 | 175 |
| dynamic | C3b-g | -65 | 1,071 | 714 | -597 | 0 | 698 | 223 |
| dynamic | Cstar_head | -143 | 1,170 | 790 | -538 | 1,149 | 0 | 268 |
| dynamic | Cstar-g | -106 | 1,120 | 738 | -515 | 0 | 717 | 232 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 100%; median net gain of that best option
-459 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C1d | -723 | 300 | 320 |
| G12 | C3b-g | -459 | 500 | 530 |
| dynamic | C3b-g | -597 | 480 | 510 |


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
| C1d | 1 | low | no | 74 | 0 | 0% | - |
| C1d | 1.5 | low | no | 74 | 0 | 0% | - |
| C1d | 1 | low | yes | 74 | 0 | 38% | 12.5 |
| C1d | 1.5 | low | yes | 74 | 0 | 0% | - |
| C1d | 1 | median | no | 74 | 0 | 0% | - |
| C1d | 1.5 | median | no | 74 | 0 | 0% | - |
| C1d | 1 | median | yes | 74 | 0 | 0% | - |
| C1d | 1.5 | median | yes | 74 | 0 | 0% | - |
| C1d | 1 | high | no | 74 | 0 | 0% | - |
| C1d | 1.5 | high | no | 74 | 0 | 0% | - |
| C1d | 1 | high | yes | 74 | 0 | 0% | - |
| C1d | 1.5 | high | yes | 74 | 0 | 0% | - |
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


### 10 kWh on the test sample, against the cheapest tariff without a battery (fade proportional)

Median NPV (share of households for which it pays):

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,866 (0%) | -3,876 (0%) | -18,866 (0%) | -12,976 (0%) | -28,866 (0%) | -21,576 (0%) |
| C1 G11 | 1.5 | -6,216 (0%) | -5,774 (0%) | -19,216 (0%) | -18,774 (0%) | -29,216 (0%) | -28,774 (0%) |
| C3b G11 | 1 | -4,242 (0%) | -2,448 (4%) | -17,242 (0%) | -11,573 (0%) | -27,242 (0%) | -20,173 (0%) |
| C3b G11 | 1.5 | -5,862 (0%) | -5,452 (0%) | -18,862 (0%) | -18,452 (0%) | -28,862 (0%) | -28,452 (0%) |
| C3b-g G12 | 1 | -2,445 (8%) | -638 (32%) | -15,445 (0%) | -10,112 (0%) | -25,445 (0%) | -18,845 (0%) |
| C3b-g G12 | 1.5 | -3,946 (0%) | -3,381 (0%) | -16,946 (0%) | -15,918 (0%) | -26,946 (0%) | -25,918 (0%) |
| C1d G11 | 1 | -5,259 (0%) | -3,363 (0%) | -18,259 (0%) | -12,463 (0%) | -28,259 (0%) | -21,063 (0%) |
| C1d G11 | 1.5 | -5,909 (0%) | -5,726 (0%) | -18,909 (0%) | -18,726 (0%) | -28,909 (0%) | -28,726 (0%) |
| C1d G12 | 1 | -4,626 (0%) | -2,700 (4%) | -17,626 (0%) | -11,800 (0%) | -27,626 (0%) | -20,400 (0%) |
| C1d G12 | 1.5 | -5,102 (0%) | -4,966 (0%) | -18,102 (0%) | -17,966 (0%) | -28,102 (0%) | -27,966 (0%) |
| C3b G11, low wear | 1 | -4,241 (0%) | -2,445 (4%) | -17,241 (0%) | -11,572 (0%) | -27,241 (0%) | -20,172 (0%) |
| C3b G11, low wear | 1.5 | -5,856 (0%) | -5,446 (0%) | -18,856 (0%) | -18,446 (0%) | -28,856 (0%) | -28,446 (0%) |
| C3b-g G12, low wear | 1 | -2,401 (8%) | -596 (32%) | -15,401 (0%) | -10,121 (0%) | -25,401 (0%) | -18,786 (0%) |
| C3b-g G12, low wear | 1.5 | -3,932 (0%) | -3,382 (0%) | -16,932 (0%) | -15,913 (0%) | -26,932 (0%) | -25,913 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,559 PLN, PV 1.5: -16,503 PLN - negative, H5 holds.

### Finance sensitivities, 10 kWh (median NPV, PLN)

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

### Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 113 | 207 | 0 | 0 |
| C1 G11 | 1.5 | 78 | 93 | 0 | 0 |
| C3b G11 | 1 | 276 | 400 | 0 | 0 |
| C3b G11 | 1.5 | 114 | 131 | 0 | 0 |
| C3b-g G12 | 1 | 456 | 627 | 0 | 27 |
| C3b-g G12 | 1.5 | 305 | 333 | 0 | 0 |
| C1d G11 | 1 | 174 | 269 | 0 | 0 |
| C1d G11 | 1.5 | 109 | 126 | 0 | 0 |
| C1d G12 | 1 | 237 | 359 | 0 | 0 |
| C1d G12 | 1.5 | 190 | 194 | 0 | 0 |
| C3b G11, low wear | 1 | 276 | 400 | 0 | 0 |
| C3b G11, low wear | 1.5 | 114 | 132 | 0 | 0 |
| C3b-g G12, low wear | 1 | 460 | 635 | 0 | 35 |
| C3b-g G12, low wear | 1.5 | 307 | 333 | 0 | 0 |

