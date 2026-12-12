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
| G11 | 1,672 | 0% |
| G12 | 1,447 | 100% |
| dynamic | 2,411 | 0% |

With a 10 kWh battery (PLN/yr, medians over households):

| tariff | controller | bill | saving, same tariff | vs cheapest | vs cheapest, net of ageing | battery export, kWh | grid charging, kWh | cycles |
|---|---|---|---|---|---|---|---|---|
| G11 | C0 | 1,672 | 0 | -226 | - | 0 | 0 | - |
| G11 | C1 | 902 | 840 | 524 | -697 | 0 | 0 | 185 |
| G11 | C3b | 727 | 1,022 | 719 | -421 | 897 | 0 | 192 |
| G11 | Cstar_head | 597 | 1,106 | 877 | -391 | 989 | 0 | 232 |
| G12 | C0 | 1,447 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 845 | 628 | 628 | -623 | 0 | 0 | 185 |
| G12 | C3b | 504 | 951 | 951 | -247 | 1,132 | 0 | 207 |
| G12 | C3b-g | 555 | 905 | 905 | -239 | 0 | 876 | 199 |
| G12 | Cstar_head | 423 | 1,106 | 1,106 | -144 | 1,513 | 0 | 239 |
| G12 | Cstar-g | 440 | 1,012 | 1,012 | -124 | 0 | 960 | 214 |
| dynamic | C0 | 2,411 | 0 | -963 | - | 0 | 0 | - |
| dynamic | C1 | 1,283 | 1,209 | 278 | -963 | 0 | 0 | 185 |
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

## PV 1.5 kWp per MWh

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
| G11 | C3b | 351 | 889 | 553 | -625 | 583 | 0 | 193 |
| G11 | Cstar_head | 113 | 1,129 | 787 | -516 | 973 | 0 | 261 |
| G12 | C0 | 951 | 0 | 0 | - | 0 | 0 | - |
| G12 | C1 | 277 | 632 | 632 | -708 | 0 | 0 | 201 |
| G12 | C3b | 167 | 783 | 783 | -441 | 789 | 0 | 204 |
| G12 | C3b-g | 118 | 806 | 806 | -363 | 0 | 675 | 202 |
| G12 | Cstar_head | -7 | 980 | 980 | -363 | 1,167 | 0 | 261 |
| G12 | Cstar-g | 31 | 937 | 937 | -255 | 0 | 746 | 221 |
| dynamic | C0 | 1,295 | 0 | -348 | - | 0 | 0 | - |
| dynamic | C1 | 363 | 930 | 528 | -780 | 0 | 0 | 201 |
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
