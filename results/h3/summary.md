# H3: capacity sweep 0-20 kWh

Design registered in PLAN.md ("H3: capacity sweep, design") before the run. Test period 2025-12-01 to 2026-11-30,
median device, capacities 0-20 kWh at 0.5C; C1 on 74 households, C3b on 25 of the test
sample. NPV at 5%, capex proportional to capacity, replacement at 70% of
capex below 80% state of health. K* = the capacity with the highest NPV (0 when nothing
pays). Valuations: **none** (no fade),
**valued** (primary: year y earns the saving of the faded capacity, read from the household's own sweep),
**proportional** (saving x state of health), **cost** (saving less replacement cost x fade / 20 %).

## Verdict (C1, valued against none, headline ageing, 10 years, without PME2)

**PV 1 kWp per MWh: H3 not supported.** Median K* (kWh) and households whose K* moves down or up, by price (PLN/kWh):

| price | K* none | K* valued | down | up | same |
|---|---|---|---|---|---|
| 250 | 10 | 10 | 0 | 26 | 48 |
| 500 | 7.5 | 7.5 | 6 | 7 | 61 |
| 750 | 5 | 0 | 45 | 0 | 29 |
| 1,000 | 0 | 0 | 0 | 0 | 74 |
| 1,250 | 0 | 0 | 0 | 0 | 74 |
| 1,500 | 0 | 0 | 0 | 0 | 74 |
| 2,000 | 0 | 0 | 0 | 0 | 74 |
| 2,500 | 0 | 0 | 0 | 0 | 74 |
| 3,000 | 0 | 0 | 0 | 0 | 74 |

**PV 1.5 kWp per MWh: H3 not supported.** Median K* (kWh) and households whose K* moves down or up, by price (PLN/kWh):

| price | K* none | K* valued | down | up | same |
|---|---|---|---|---|---|
| 250 | 7.5 | 10 | 2 | 43 | 29 |
| 500 | 5 | 7.5 | 6 | 12 | 56 |
| 750 | 5 | 5 | 11 | 2 | 61 |
| 1,000 | 2.5 | 0 | 30 | 3 | 41 |
| 1,250 | 0 | 0 | 6 | 0 | 68 |
| 1,500 | 0 | 0 | 0 | 0 | 74 |
| 2,000 | 0 | 0 | 0 | 0 | 74 |
| 2,500 | 0 | 0 | 0 | 0 | 74 |
| 3,000 | 0 | 0 | 0 | 0 | 74 |

### The same count for every variant (reported, not used for the verdict)

| variant | PV 1 | PV 1.5 |
|---|---|---|
| valued, headline | not supported | not supported |
| proportional, headline | supported | supported |
| cost, headline | supported | supported |
| valued, naumann_lfp pack | supported | supported |
| valued, naumann_lfp field | not supported | supported |
| valued, lfp_250ah lab | not supported | not supported |
| valued, lfp_250ah field | not supported | not supported |
| valued, lfp_sony_murata lab | not supported | not supported |
| valued, lfp_sony_murata field | not supported | not supported |
| valued, with PME2 | not supported | not supported |
| valued, 15 years | not supported | not supported |
| C3b, valued, headline | not supported | not supported |
| C3b, cost, headline | supported | supported |

"cost" as built charges the capital twice (capex up front plus replacement cost x fade, no residual value), so it leans towards small batteries; found after the run (PLAN.md, "H3: result").

## C1, PV 1 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,855.72 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 148.02 | 0.00 | 2,258.50 | 87.50 | 309.55 | 0.38 | 2.01 | -3,857.01 | -4,048.93 | -4,048.93 |
| 5.00 | 463.98 | 0.00 | 1,763.64 | 68.77 | 268.97 | 0.40 | 1.93 | -6,417.31 | -6,885.12 | -6,885.12 |
| 7.50 | 704.52 | 0.00 | 1,464.99 | 56.13 | 224.16 | 0.45 | 1.85 | -9,559.88 | -10,077.54 | -10,077.54 |
| 10.00 | 836.48 | 0.00 | 1,320.17 | 49.36 | 184.65 | 0.48 | 1.79 | -13,540.91 | -13,988.41 | -9,572.63 |
| 12.50 | 870.04 | 0.00 | 1,261.23 | 46.30 | 152.88 | 0.51 | 1.74 | -18,281.77 | -18,408.22 | -11,414.72 |
| 15.00 | 885.34 | 0.00 | 1,206.29 | 44.62 | 129.81 | 0.53 | 1.70 | -23,163.61 | -23,233.48 | -14,270.20 |
| 20.00 | 916.81 | 0.00 | 1,152.90 | 43.02 | 99.51 | 0.55 | 1.64 | -32,920.64 | -32,972.03 | -20,972.03 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 10 | 10 | 7.5 |
| 500 | 7.5 | 7.5 | 7.5 | 5 |
| 750 | 5 | 0 | 0 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 12.5 | 10 | 10 |
| 500 | 10 | 10 | 10 | 8.75 |
| 750 | 10 | 10 | 10 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 770 | 855 |
| valued | 680 | 810 |
| proportional | 680 | 755 |
| cost | 510 | 520 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C1, PV 1.5 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,688.93 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 324.11 | 0.00 | 2,024.87 | 88.56 | 326.09 | 0.43 | 2.10 | -2,497.30 | -3,547.46 | -3,547.46 |
| 5.00 | 626.97 | 0.00 | 1,506.73 | 69.34 | 285.47 | 0.46 | 2.04 | -5,158.72 | -5,740.27 | -5,740.27 |
| 7.50 | 782.89 | 0.00 | 1,176.73 | 56.67 | 239.35 | 0.50 | 1.97 | -8,954.74 | -9,300.03 | -9,300.03 |
| 10.00 | 871.89 | 0.00 | 1,003.32 | 50.37 | 198.07 | 0.54 | 1.90 | -13,267.47 | -13,496.49 | -12,801.04 |
| 12.50 | 926.49 | 0.00 | 901.97 | 47.10 | 166.33 | 0.58 | 1.85 | -17,845.92 | -18,068.94 | -16,659.62 |
| 15.00 | 952.84 | 0.00 | 866.64 | 45.38 | 141.90 | 0.60 | 1.81 | -22,642.39 | -22,775.56 | -16,035.65 |
| 20.00 | 985.00 | 0.00 | 804.92 | 43.30 | 108.79 | 0.63 | 1.76 | -32,394.09 | -32,557.66 | -21,301.56 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 10 | 7.5 | 7.5 |
| 500 | 5 | 7.5 | 5 | 5 |
| 750 | 5 | 5 | 5 | 0 |
| 1,000 | 2.5 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 12.5 | 15 | 11.25 | 7.5 |
| 500 | 7.5 | 7.5 | 5 | 5 |
| 750 | 5 | 5 | 5 | 0 |
| 1,000 | 2.5 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,030 | 1,030 |
| valued | 910 | 910 |
| proportional | 880 | 880 |
| cost | 655 | 655 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,654.47 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 384.28 | 151.52 | 2,269.96 | 104.37 | 264.85 | 0.30 | 1.87 | -2,032.68 | -2,376.98 | -2,376.98 |
| 5.00 | 619.62 | 411.12 | 2,007.44 | 94.95 | 242.20 | 0.31 | 1.83 | -5,215.45 | -5,625.85 | -5,625.85 |
| 7.50 | 870.25 | 663.30 | 1,900.02 | 87.68 | 217.48 | 0.32 | 1.75 | -8,280.17 | -8,884.32 | -8,884.32 |
| 10.00 | 1,022.14 | 897.44 | 1,875.10 | 84.21 | 192.08 | 0.31 | 1.68 | -12,107.31 | -12,646.77 | -8,158.13 |
| 12.50 | 1,071.97 | 1,092.41 | 1,847.43 | 81.38 | 170.02 | 0.30 | 1.59 | -16,722.57 | -16,875.43 | -10,081.73 |
| 15.00 | 1,095.57 | 1,191.38 | 1,828.42 | 79.02 | 150.14 | 0.29 | 1.52 | -21,540.29 | -21,632.87 | -12,897.40 |
| 20.00 | 1,121.17 | 1,272.12 | 1,803.64 | 76.05 | 118.06 | 0.25 | 1.40 | -31,342.65 | -31,392.22 | -19,392.22 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 12.5 | 10 | 10 |
| 500 | 7.5 | 7.5 | 7.5 | 5 |
| 750 | 5 | 2.5 | 2.5 | 2.5 |
| 1,000 | 2.5 | 2.5 | 2.5 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 12.5 | 12.5 | 12.5 | 10 |
| 500 | 10 | 10 | 10 | 10 |
| 750 | 10 | 10 | 10 | 2.5 |
| 1,000 | 5 | 5 | 2.5 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,210 | 1,210 |
| valued | 1,100 | 1,110 |
| proportional | 1,060 | 1,060 |
| cost | 800 | 800 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 1% (1% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1.5 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,545.03 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 409.25 | 178.87 | 2,140.04 | 103.56 | 289.01 | 0.32 | 1.96 | -1,839.87 | -2,150.99 | -2,150.99 |
| 5.00 | 647.49 | 434.39 | 1,847.23 | 94.82 | 263.71 | 0.34 | 1.92 | -5,000.27 | -5,290.72 | -5,290.72 |
| 7.50 | 835.48 | 474.62 | 1,512.35 | 83.15 | 230.65 | 0.35 | 1.82 | -8,548.63 | -8,811.34 | -8,811.34 |
| 10.00 | 888.59 | 583.01 | 1,460.94 | 79.72 | 192.82 | 0.35 | 1.72 | -13,138.51 | -13,303.97 | -12,654.01 |
| 12.50 | 963.05 | 716.35 | 1,432.59 | 77.67 | 168.07 | 0.33 | 1.64 | -17,563.61 | -17,894.83 | -16,698.54 |
| 15.00 | 1,008.65 | 811.70 | 1,427.92 | 76.16 | 148.48 | 0.32 | 1.58 | -22,211.46 | -22,374.70 | -15,483.62 |
| 20.00 | 1,134.33 | 820.76 | 1,343.04 | 72.30 | 118.55 | 0.29 | 1.48 | -31,241.03 | -31,603.38 | -20,964.39 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 10 | 7.5 | 7.5 |
| 500 | 5 | 5 | 5 | 5 |
| 750 | 5 | 2.5 | 2.5 | 2.5 |
| 1,000 | 2.5 | 2.5 | 2.5 | 0 |
| 1,250 | 2.5 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

K* by price, with PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 15 | 15 | 15 | 7.5 |
| 500 | 5 | 5 | 5 | 5 |
| 750 | 5 | 2.5 | 2.5 | 2.5 |
| 1,000 | 2.5 | 2.5 | 2.5 | 0 |
| 1,250 | 2.5 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,260 | 1,260 |
| valued | 1,140 | 1,140 |
| proportional | 1,100 | 1,100 |
| cost | 830 | 830 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 3% (3% with PME2), valued 1% (1% with PME2), proportional 1% (1% with PME2), cost 0% (0% with PME2).
