# Import tariffs: G11, G12 and dynamic (2026 rates)

Design registered in PLAN.md ("Import tariffs G12 and dynamic, design") before the run. 25 households of the test
sample, 10 kWh / 5 kW, median device, headline ageing. G12: night zone 13-15 and 22-6, energy 0.7027 / 0.4665 and
distribution 0.4476 / 0.1425 PLN/kWh (day / night). Dynamic: (hourly day-ahead price + 0.087) x 1.23 with G12
distribution. C3b-g and C*-g may charge from the grid and may not export from the battery. "vs cheapest" compares
with the household's cheapest tariff without a battery, the battery's own value.

## PV 1 kWp per MWh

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
| G11 | C3b | 506 | 949 | 688 | -483 | 1,086 | 0 | 179 |
| G11 | Cstar_head | 328 | 1,133 | 888 | -361 | 1,322 | 0 | 236 |
| G12 | C0 | 1,218 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 680 | 535 | 535 | -710 | 0 | 0 | 185 |
| G12 | C3b | 366 | 893 | 893 | -386 | 1,519 | 0 | 198 |
| G12 | C3b-g | 265 | 958 | 958 | -205 | 0 | 870 | 201 |
| G12 | Cstar_head | 141 | 1,097 | 1,097 | -169 | 1,564 | 0 | 239 |
| G12 | Cstar-g | 165 | 1,073 | 1,073 | -84 | 0 | 915 | 214 |
| dynamic | C0 | 2,185 | 0 | -968 | - | 0 | 0 | - |
| dynamic | C1 | 1,109 | 1,156 | 192 | -1,042 | 0 | 0 | 185 |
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

## PV 1.5 kWp per MWh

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
| G11 | C3b | 159 | 769 | 456 | -742 | 616 | 0 | 185 |
| G11 | Cstar_head | -63 | 972 | 672 | -631 | 960 | 0 | 265 |
| G12 | C0 | 645 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 137 | 510 | 510 | -829 | 0 | 0 | 201 |
| G12 | C3b | 30 | 635 | 635 | -654 | 1,055 | 0 | 202 |
| G12 | C3b-g | -104 | 742 | 742 | -459 | 0 | 648 | 206 |
| G12 | Cstar_head | -230 | 881 | 881 | -467 | 1,285 | 0 | 266 |
| G12 | Cstar-g | -142 | 817 | 817 | -397 | 0 | 676 | 223 |
| dynamic | C0 | 1,022 | 0 | -382 | - | 0 | 0 | - |
| dynamic | C1 | 203 | 826 | 424 | -901 | 0 | 0 | 201 |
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
| G11 | C3b | -742 | 310 | 330 |
| G12 | C3b-g | -459 | 500 | 530 |
| dynamic | C3b-g | -597 | 480 | 510 |
