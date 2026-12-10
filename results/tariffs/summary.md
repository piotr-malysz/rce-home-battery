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
| G11 | 1,444 | 0% |
| G12 | 1,218 | 100% |
| dynamic | 2,185 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,444 | 0 | -222 | - | 0 | 0 | - |
| G11 | C1 | 763 | 739 | 449 | -805 | 0 | 0 | 185 |
| G11 | C3b | 497 | 982 | 709 | -428 | 729 | 0 | 170 |
| G11 | Cstar_head | 365 | 1,081 | 831 | -378 | 701 | 0 | 218 |
| G12 | C0 | 1,218 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 692 | 522 | 522 | -719 | 0 | 0 | 185 |
| G12 | C3b | 359 | 905 | 905 | -284 | 882 | 0 | 170 |
| G12 | C3b-g | 293 | 921 | 921 | -227 | 0 | 874 | 196 |
| G12 | Cstar_head | 252 | 977 | 977 | -224 | 782 | 0 | 217 |
| G12 | Cstar-g | 197 | 1,047 | 1,047 | -118 | 0 | 829 | 219 |
| dynamic | C0 | 2,185 | 0 | -967 | - | 0 | 0 | - |
| dynamic | C1 | 1,116 | 1,149 | 186 | -1,047 | 0 | 0 | 185 |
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

## PV 1.5 kWp per MWh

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
| G11 | C3b | 159 | 800 | 466 | -688 | 229 | 0 | 177 |
| G11 | Cstar_head | 9 | 929 | 625 | -632 | 695 | 0 | 238 |
| G12 | C0 | 647 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 151 | 499 | 499 | -837 | 0 | 0 | 201 |
| G12 | C3b | 22 | 646 | 646 | -549 | 246 | 0 | 171 |
| G12 | C3b-g | -85 | 729 | 729 | -469 | 0 | 615 | 208 |
| G12 | Cstar_head | -148 | 793 | 793 | -484 | 700 | 0 | 236 |
| G12 | Cstar-g | -124 | 785 | 785 | -431 | 0 | 671 | 225 |
| dynamic | C0 | 1,022 | 0 | -387 | - | 0 | 0 | - |
| dynamic | C1 | 211 | 827 | 419 | -909 | 0 | 0 | 201 |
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
