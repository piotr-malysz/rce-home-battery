# H3: capacity sweep 0-20 kWh

Design registered in PLAN.md ("H3: capacity sweep, design") before the run. Test period 2025-12-01 to 2026-11-30,
median device, capacities 0-20 kWh at 0.5C; C1 on 74 households, C3b on 25 of the test
sample. NPV at 5%, capex proportional to capacity, replacement at 70% of
capex below 80% state of health. K* = the capacity with the highest NPV (0 when nothing
pays). Valuations: **none** (no fade),
**valued** (primary: year y earns the saving of the faded capacity, read from the household's own sweep),
**proportional** (saving x state of health), **cost** (saving less replacement cost x fade / 20 %).

## Verdict (C1, valued against none, headline ageing, 10 years, without PME2)

**PV 1 kWp per MWh: H3 reversed.** Median K* (kWh) and households whose K* moves down or up, by price (PLN/kWh):

| price | K* none | K* valued | down | up | same |
|---|---|---|---|---|---|
| 250 | 10 | 10 | 0 | 23 | 51 |
| 500 | 7.5 | 7.5 | 5 | 9 | 60 |
| 750 | 0 | 0 | 11 | 0 | 63 |
| 1,000 | 0 | 0 | 0 | 0 | 74 |
| 1,250 | 0 | 0 | 0 | 0 | 74 |
| 1,500 | 0 | 0 | 0 | 0 | 74 |
| 2,000 | 0 | 0 | 0 | 0 | 74 |
| 2,500 | 0 | 0 | 0 | 0 | 74 |
| 3,000 | 0 | 0 | 0 | 0 | 74 |

**PV 1.5 kWp per MWh: H3 not supported.** Median K* (kWh) and households whose K* moves down or up, by price (PLN/kWh):

| price | K* none | K* valued | down | up | same |
|---|---|---|---|---|---|
| 250 | 7.5 | 7.5 | 1 | 20 | 53 |
| 500 | 5 | 5 | 0 | 7 | 67 |
| 750 | 5 | 2.5 | 18 | 2 | 54 |
| 1,000 | 0 | 0 | 9 | 0 | 65 |
| 1,250 | 0 | 0 | 0 | 0 | 74 |
| 1,500 | 0 | 0 | 0 | 0 | 74 |
| 2,000 | 0 | 0 | 0 | 0 | 74 |
| 2,500 | 0 | 0 | 0 | 0 | 74 |
| 3,000 | 0 | 0 | 0 | 0 | 74 |

### The same count for every variant (reported, not used for the verdict)

| variant | PV 1 | PV 1.5 |
|---|---|---|
| valued, headline | reversed | not supported |
| proportional, headline | supported | supported |
| cost, headline | supported | supported |
| valued, naumann_lfp pack | supported | supported |
| valued, naumann_lfp field | not supported | supported |
| valued, lfp_250ah lab | reversed | not supported |
| valued, lfp_250ah field | reversed | not supported |
| valued, lfp_sony_murata lab | not supported | not supported |
| valued, lfp_sony_murata field | reversed | not supported |
| valued, with PME2 | not supported | not supported |
| valued, 15 years | not supported | not supported |
| C3b, valued, headline | not supported | not supported |
| C3b, cost, headline | supported | supported |

"cost" as built charges the capital twice (capex up front plus replacement cost x fade, no residual value), so it leans towards small batteries; found after the run (PLAN.md, "H3: result").

## C1, PV 1 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,903.71 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 147.83 | 0.00 | 2,259.86 | 87.50 | 309.55 | 0.38 | 2.01 | -3,858.47 | -4,049.02 | -4,049.02 |
| 5.00 | 434.36 | 0.00 | 1,767.47 | 68.77 | 268.97 | 0.40 | 1.93 | -6,645.97 | -7,161.08 | -7,161.08 |
| 7.50 | 642.92 | 0.00 | 1,471.47 | 56.13 | 224.16 | 0.45 | 1.85 | -10,035.52 | -10,531.83 | -10,531.83 |
| 10.00 | 745.30 | 0.00 | 1,320.19 | 49.36 | 184.65 | 0.48 | 1.79 | -14,244.99 | -14,558.57 | -9,959.44 |
| 12.50 | 780.60 | 0.00 | 1,261.25 | 46.30 | 152.88 | 0.51 | 1.74 | -18,972.39 | -19,085.89 | -11,981.38 |
| 15.00 | 800.36 | 0.00 | 1,206.31 | 44.62 | 129.81 | 0.53 | 1.70 | -23,819.82 | -23,909.29 | -14,938.44 |
| 20.00 | 827.27 | 0.00 | 1,152.92 | 43.02 | 99.51 | 0.55 | 1.64 | -33,612.01 | -33,688.47 | -21,688.47 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 10 | 10 | 7.5 |
| 500 | 7.5 | 7.5 | 7.5 | 0 |
| 750 | 0 | 0 | 0 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 10 | 10 | 10 |
| 500 | 10 | 10 | 10 | 0 |
| 750 | 10 | 10 | 0 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 685 | 780 |
| valued | 600 | 750 |
| proportional | 600 | 690 |
| cost | 450 | 470 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C1, PV 1.5 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,772.19 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 280.00 | 0.00 | 2,057.16 | 88.56 | 326.09 | 0.43 | 2.10 | -2,837.92 | -3,469.38 | -3,469.38 |
| 5.00 | 530.04 | 0.00 | 1,506.90 | 69.34 | 285.47 | 0.46 | 2.04 | -5,907.20 | -6,353.01 | -6,353.01 |
| 7.50 | 670.88 | 0.00 | 1,178.91 | 56.67 | 239.35 | 0.50 | 1.97 | -9,819.65 | -10,143.39 | -10,143.39 |
| 10.00 | 747.78 | 0.00 | 1,003.34 | 50.37 | 198.07 | 0.54 | 1.90 | -14,225.87 | -14,503.02 | -14,015.52 |
| 12.50 | 792.92 | 0.00 | 901.99 | 47.10 | 166.33 | 0.58 | 1.85 | -18,877.27 | -19,063.16 | -18,037.22 |
| 15.00 | 813.34 | 0.00 | 866.66 | 45.38 | 141.90 | 0.60 | 1.81 | -23,719.62 | -23,824.55 | -16,969.39 |
| 20.00 | 831.46 | 0.00 | 804.94 | 43.30 | 108.79 | 0.63 | 1.76 | -33,579.65 | -33,625.84 | -22,220.41 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 7.5 | 7.5 | 7.5 |
| 500 | 5 | 5 | 5 | 3.75 |
| 750 | 5 | 2.5 | 2.5 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 11.25 | 12.5 | 10 | 7.5 |
| 500 | 5 | 5 | 5 | 3.75 |
| 750 | 5 | 2.5 | 2.5 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 870 | 870 |
| valued | 760 | 760 |
| proportional | 750 | 750 |
| cost | 560 | 560 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,690.75 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 366.39 | 243.60 | 2,367.74 | 105.96 | 242.08 | 0.36 | 1.89 | -2,170.85 | -2,456.16 | -2,456.16 |
| 5.00 | 565.39 | 547.75 | 2,191.92 | 99.82 | 218.89 | 0.37 | 1.85 | -5,634.22 | -6,006.58 | -6,006.58 |
| 7.50 | 828.03 | 829.50 | 2,122.28 | 94.53 | 199.87 | 0.37 | 1.78 | -8,606.21 | -9,225.91 | -9,225.91 |
| 10.00 | 948.97 | 1,085.90 | 2,103.13 | 91.03 | 178.98 | 0.36 | 1.70 | -12,672.34 | -13,044.34 | -8,116.81 |
| 12.50 | 1,036.58 | 1,256.10 | 2,054.35 | 87.41 | 160.68 | 0.35 | 1.63 | -16,995.82 | -17,351.56 | -10,399.26 |
| 15.00 | 1,088.61 | 1,364.89 | 2,022.93 | 84.61 | 143.38 | 0.34 | 1.56 | -21,594.06 | -21,800.52 | -13,135.17 |
| 20.00 | 1,121.54 | 1,476.06 | 1,990.81 | 81.62 | 113.92 | 0.30 | 1.45 | -31,339.76 | -31,386.82 | -19,386.82 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 12.5 | 10 | 7.5 |
| 500 | 7.5 | 7.5 | 7.5 | 5 |
| 750 | 2.5 | 2.5 | 2.5 | 2.5 |
| 1,000 | 2.5 | 2.5 | 2.5 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 12.5 | 15 | 12.5 | 10 |
| 500 | 10 | 10 | 10 | 10 |
| 750 | 10 | 10 | 10 | 2.5 |
| 1,000 | 2.5 | 2.5 | 2.5 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,130 | 1,130 |
| valued | 1,020 | 1,030 |
| proportional | 1,000 | 1,000 |
| cost | 750 | 750 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1.5 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,564.70 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 346.64 | 267.87 | 2,227.08 | 105.42 | 263.79 | 0.39 | 1.97 | -2,323.35 | -2,610.08 | -2,610.08 |
| 5.00 | 515.95 | 551.55 | 2,018.56 | 99.58 | 239.71 | 0.40 | 1.93 | -6,015.99 | -6,277.11 | -6,277.11 |
| 7.50 | 704.58 | 482.32 | 1,605.76 | 86.19 | 213.76 | 0.40 | 1.84 | -9,559.44 | -10,145.86 | -10,145.86 |
| 10.00 | 769.36 | 616.02 | 1,567.61 | 82.78 | 184.71 | 0.39 | 1.74 | -14,059.22 | -14,247.95 | -13,980.91 |
| 12.50 | 819.74 | 675.94 | 1,549.95 | 80.20 | 158.47 | 0.38 | 1.67 | -18,670.15 | -18,908.27 | -18,219.26 |
| 15.00 | 879.82 | 784.78 | 1,535.16 | 78.63 | 143.17 | 0.36 | 1.61 | -23,206.23 | -23,508.42 | -16,610.77 |
| 20.00 | 952.09 | 949.81 | 1,490.15 | 76.07 | 118.01 | 0.34 | 1.52 | -32,648.24 | -32,825.48 | -21,798.24 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 10 | 7.5 | 7.5 |
| 500 | 5 | 5 | 5 | 2.5 |
| 750 | 2.5 | 2.5 | 2.5 | 0 |
| 1,000 | 2.5 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 15 | 15 | 15 | 7.5 |
| 500 | 5 | 5 | 5 | 2.5 |
| 750 | 2.5 | 2.5 | 2.5 | 0 |
| 1,000 | 2.5 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,070 | 1,070 |
| valued | 950 | 950 |
| proportional | 930 | 930 |
| cost | 690 | 690 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).
