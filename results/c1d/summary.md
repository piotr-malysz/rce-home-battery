# C1d across capacity, tariffs and cost

Design registered in PLAN.md ("C1d across capacity, tariffs and cost, design") before the runs. C1d = C1 with
forecast-based delayed charging (safety 0.8), as tested in results/c5_test. Test period 2025-12-01 to 2026-11-30,
median device. Earlier results are unchanged; C1, C3b, C3b-g and C* below come from their own runs.

## Capacity sweep, G11 (H3 design, C1d added)

Median break-even battery price (PLN/kWh, the highest price at which some capacity has positive NPV), headline
ageing, 10 years, capex proportional to capacity as in H3. "all" = 74 households, "sample" = the 25 of the test sample.

| PV | controller | households | valued | valued +PME2 | proportional | proportional +PME2 |
|---|---|---|---|---|---|---|
| 1 | C1 | 74 | 590 | 760 | 590 | 715 |
| 1 | C1d | 74 | 660 | 855 | 660 | 805 |
| 1 | C1 | 25 | 580 | 760 | 590 | 720 |
| 1 | C1d | 25 | 650 | 820 | 660 | 790 |
| 1 | C3b | 25 | 1,070 | 1,120 | 1,060 | 1,060 |
| 1.5 | C1 | 74 | 730 | 775 | 720 | 730 |
| 1.5 | C1d | 74 | 690 | 805 | 690 | 750 |
| 1.5 | C1 | 25 | 720 | 770 | 700 | 720 |
| 1.5 | C1d | 25 | 660 | 740 | 650 | 700 |
| 1.5 | C3b | 25 | 960 | 960 | 940 | 940 |

Break-even under each ageing combination (fade valued, no subsidy, all households, median PLN/kWh):

| model | scenario | PV 1: C1 | PV 1: C1d | PV 1: C1d higher for | PV 1.5: C1 | PV 1.5: C1d | PV 1.5: C1d higher for |
|---|---|---|---|---|---|---|---|
| lfp_250ah | field | 530 | 630 | 100% | 500 | 560 | 85% |
| lfp_250ah | lab | 630 | 700 | 96% | 790 | 735 | 18% |
| lfp_sony_murata | field | 510 | 630 | 100% | 500 | 580 | 92% |
| lfp_sony_murata | lab | 620 | 700 | 96% | 785 | 730 | 22% |
| naumann_lfp | field | 430 | 640 | 100% | 490 | 670 | 100% |
| naumann_lfp | lab | 590 | 660 | 99% | 730 | 690 | 24% |
| naumann_lfp | pack | 390 | 450 | 100% | 480 | 490 | 50% |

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
| 1 | 2.5 | 132 | 140 | 76 | 100% | 0.38 / 0.18 |
| 1 | 5 | 421 | 465 | 148 | 100% | 0.40 / 0.25 |
| 1 | 7.5 | 630 | 699 | 178 | 100% | 0.45 / 0.33 |
| 1 | 10 | 734 | 821 | 198 | 100% | 0.48 / 0.39 |
| 1 | 12.5 | 772 | 877 | 208 | 100% | 0.51 / 0.43 |
| 1 | 15 | 788 | 911 | 222 | 100% | 0.53 / 0.47 |
| 1 | 20 | 816 | 939 | 244 | 100% | 0.55 / 0.51 |
| 1.5 | 2.5 | 256 | 206 | 37 | 95% | 0.43 / 0.17 |
| 1.5 | 5 | 521 | 502 | 107 | 100% | 0.46 / 0.25 |
| 1.5 | 7.5 | 662 | 665 | 146 | 100% | 0.50 / 0.34 |
| 1.5 | 10 | 739 | 767 | 169 | 100% | 0.54 / 0.41 |
| 1.5 | 12.5 | 779 | 819 | 189 | 100% | 0.58 / 0.47 |
| 1.5 | 15 | 802 | 839 | 208 | 100% | 0.60 / 0.51 |
| 1.5 | 20 | 825 | 869 | 241 | 100% | 0.63 / 0.57 |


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
| G11 | 1,444 | 0% |
| G12 | 1,218 | 100% |
| dynamic | 2,185 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,444 | 0 | -222 | - | 0 | 0 | - |
| G11 | C1 | 763 | 739 | 449 | -805 | 0 | 0 | 185 |
| G11 | C1d | 687 | 804 | 531 | -606 | 0 | 0 | 180 |
| G11 | C3b | 497 | 982 | 709 | -428 | 729 | 0 | 170 |
| G11 | Cstar_head | 365 | 1,081 | 831 | -378 | 701 | 0 | 218 |
| G12 | C0 | 1,218 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 692 | 522 | 522 | -719 | 0 | 0 | 185 |
| G12 | C1d | 574 | 622 | 622 | -528 | 0 | 0 | 180 |
| G12 | C3b | 359 | 905 | 905 | -284 | 882 | 0 | 170 |
| G12 | C3b-g | 293 | 921 | 921 | -227 | 0 | 874 | 196 |
| G12 | Cstar_head | 252 | 977 | 977 | -224 | 782 | 0 | 217 |
| G12 | Cstar-g | 197 | 1,047 | 1,047 | -118 | 0 | 829 | 219 |
| dynamic | C0 | 2,185 | 0 | -967 | - | 0 | 0 | - |
| dynamic | C1 | 1,116 | 1,149 | 186 | -1,047 | 0 | 0 | 185 |
| dynamic | C1d | 1,011 | 1,251 | 242 | -873 | 0 | 0 | 180 |
| dynamic | C3b | 960 | 1,337 | 318 | -750 | 0 | 0 | 156 |
| dynamic | C3b-g | 494 | 1,697 | 688 | -562 | 0 | 913 | 223 |
| dynamic | Cstar_head | 335 | 1,867 | 881 | -366 | 903 | 0 | 229 |
| dynamic | Cstar-g | 314 | 1,882 | 867 | -404 | 0 | 941 | 229 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 96%, G12 C3b 4%; median net gain of that best option
-227 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -428 | 490 | 700 |
| G12 | C3b-g | -227 | 630 | 900 |
| dynamic | C3b-g | -562 | 470 | 670 |

### PV 1.5 kWp per MWh

Without a battery (PLN/yr):

| tariff | bill, median | cheapest for |
|---|---|---|
| G11 | 958 | 0% |
| G12 | 647 | 100% |
| dynamic | 1,022 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 958 | 0 | -244 | - | 0 | 0 | - |
| G11 | C1 | 206 | 738 | 402 | -905 | 0 | 0 | 201 |
| G11 | C1d | 166 | 714 | 439 | -734 | 0 | 0 | 190 |
| G11 | C3b | 159 | 800 | 466 | -688 | 229 | 0 | 177 |
| G11 | Cstar_head | 9 | 929 | 625 | -632 | 695 | 0 | 238 |
| G12 | C0 | 647 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 151 | 499 | 499 | -837 | 0 | 0 | 201 |
| G12 | C1d | 111 | 554 | 554 | -634 | 0 | 0 | 190 |
| G12 | C3b | 22 | 646 | 646 | -549 | 246 | 0 | 171 |
| G12 | C3b-g | -85 | 729 | 729 | -469 | 0 | 615 | 208 |
| G12 | Cstar_head | -148 | 793 | 793 | -484 | 700 | 0 | 236 |
| G12 | Cstar-g | -124 | 785 | 785 | -431 | 0 | 671 | 225 |
| dynamic | C0 | 1,022 | 0 | -387 | - | 0 | 0 | - |
| dynamic | C1 | 211 | 827 | 419 | -909 | 0 | 0 | 201 |
| dynamic | C1d | 177 | 863 | 439 | -737 | 0 | 0 | 190 |
| dynamic | C3b | 139 | 890 | 475 | -676 | 0 | 0 | 173 |
| dynamic | C3b-g | -35 | 1,051 | 692 | -623 | 0 | 673 | 219 |
| dynamic | Cstar_head | -99 | 1,127 | 717 | -568 | 771 | 0 | 244 |
| dynamic | Cstar-g | -96 | 1,101 | 715 | -525 | 0 | 652 | 227 |

Best causal option per household (tariff and controller with the highest net gain against the cheapest no-battery
tariff): G12 C3b-g 100%; median net gain of that best option
-469 PLN/yr.

Break-even price of 10 kWh, best causal controller per tariff, against the cheapest no-battery tariff (fade
proportional, 10 years, median over households):

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -688 | 320 | 450 |
| G12 | C3b-g | -469 | 490 | 710 |
| dynamic | C3b-g | -623 | 470 | 670 |


## Cost scenarios with C1d

Design registered in PLAN.md ("Cost scenarios, design") before the run. Installed cost F + v K (gross PLN): low F 2 000,
v 700; median F 8 000, v 1 400; high F 8 000, v 2 400 (10 kWh: 9 000 / 22 000 / 32 000). Central finance: 5 % real,
10 years, battery replaced below 80 % state of health at v falling 3 % a year, no residual value. PME2 as before.
Headline ageing. NPV medians over households (PLN); "pays" = share of households with a positive NPV.

### Best capacity, G11, against no battery on G11 (H3 sweeps, fade valued)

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
| C1d | 1 | low | no | 74 | 0 | 0% | - |
| C1d | 1.5 | low | no | 74 | 0 | 0% | - |
| C1d | 1 | low | yes | 74 | 0 | 43% | 10 |
| C1d | 1.5 | low | yes | 74 | 0 | 22% | 10 |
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


### 10 kWh on the test sample, against the cheapest tariff without a battery (fade proportional)

Median NPV (share of households for which it pays):

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,922 (0%) | -3,222 (0%) | -18,922 (0%) | -12,322 (0%) | -28,922 (0%) | -20,922 (0%) |
| C1 G11 | 1.5 | -6,281 (0%) | -3,581 (0%) | -19,281 (0%) | -12,681 (0%) | -29,281 (0%) | -21,281 (0%) |
| C3b G11 | 1 | -4,073 (0%) | -1,373 (8%) | -17,073 (0%) | -10,473 (0%) | -27,073 (0%) | -19,073 (0%) |
| C3b G11 | 1.5 | -5,789 (0%) | -3,089 (0%) | -18,789 (0%) | -12,189 (0%) | -28,789 (0%) | -20,789 (0%) |
| C3b-g G12 | 1 | -2,665 (8%) | 35 (52%) | -15,665 (0%) | -9,065 (0%) | -25,665 (0%) | -17,665 (0%) |
| C3b-g G12 | 1.5 | -4,030 (0%) | -1,330 (16%) | -17,030 (0%) | -10,430 (0%) | -27,030 (0%) | -19,030 (0%) |
| C1d G11 | 1 | -5,322 (0%) | -2,622 (0%) | -18,322 (0%) | -11,722 (0%) | -28,322 (0%) | -20,322 (0%) |
| C1d G11 | 1.5 | -5,967 (0%) | -3,267 (0%) | -18,967 (0%) | -12,367 (0%) | -28,967 (0%) | -20,967 (0%) |
| C1d G12 | 1 | -4,696 (0%) | -1,996 (0%) | -17,696 (0%) | -11,096 (0%) | -27,696 (0%) | -19,696 (0%) |
| C1d G12 | 1.5 | -5,183 (0%) | -2,483 (0%) | -18,183 (0%) | -11,583 (0%) | -28,183 (0%) | -20,183 (0%) |
| C3b G11, low wear | 1 | -4,172 (0%) | -1,472 (8%) | -17,172 (0%) | -10,572 (0%) | -27,172 (0%) | -19,172 (0%) |
| C3b G11, low wear | 1.5 | -5,961 (0%) | -3,261 (0%) | -18,961 (0%) | -12,361 (0%) | -28,961 (0%) | -20,961 (0%) |
| C3b-g G12, low wear | 1 | -2,597 (8%) | 103 (56%) | -15,597 (0%) | -8,997 (0%) | -25,597 (0%) | -17,597 (0%) |
| C3b-g G12, low wear | 1.5 | -4,014 (0%) | -1,314 (16%) | -17,014 (0%) | -10,414 (0%) | -27,014 (0%) | -19,014 (0%) |


**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,669 PLN, PV 1.5: -16,546 PLN - negative, H5 holds.

### Finance sensitivities, 10 kWh (median NPV, PLN)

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

### Break-even battery price v* (PLN per kWh of battery, 10 kWh, central finance, median household)

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 108 | 240 | 0 | 0 |
| C1 G11 | 1.5 | 72 | 188 | 0 | 0 |
| C3b G11 | 1 | 293 | 504 | 0 | 0 |
| C3b G11 | 1.5 | 121 | 259 | 0 | 0 |
| C3b-g G12 | 1 | 434 | 705 | 0 | 105 |
| C3b-g G12 | 1.5 | 297 | 510 | 0 | 0 |
| C1d G11 | 1 | 168 | 325 | 0 | 0 |
| C1d G11 | 1.5 | 103 | 233 | 0 | 0 |
| C1d G12 | 1 | 230 | 415 | 0 | 0 |
| C1d G12 | 1.5 | 182 | 345 | 0 | 0 |
| C3b G11, low wear | 1 | 283 | 490 | 0 | 0 |
| C3b G11, low wear | 1.5 | 104 | 234 | 0 | 0 |
| C3b-g G12, low wear | 1 | 440 | 715 | 0 | 115 |
| C3b-g G12, low wear | 1.5 | 299 | 512 | 0 | 0 |

