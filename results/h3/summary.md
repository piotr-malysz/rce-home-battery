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
| 250 | 10 | 10 | 0 | 24 | 50 |
| 500 | 7.5 | 7.5 | 5 | 9 | 60 |
| 750 | 0 | 0 | 6 | 0 | 68 |
| 1,000 | 0 | 0 | 0 | 0 | 74 |
| 1,250 | 0 | 0 | 0 | 0 | 74 |
| 1,500 | 0 | 0 | 0 | 0 | 74 |
| 2,000 | 0 | 0 | 0 | 0 | 74 |
| 2,500 | 0 | 0 | 0 | 0 | 74 |
| 3,000 | 0 | 0 | 0 | 0 | 74 |

**PV 1.5 kWp per MWh: H3 not supported.** Median K* (kWh) and households whose K* moves down or up, by price (PLN/kWh):

| price | K* none | K* valued | down | up | same |
|---|---|---|---|---|---|
| 250 | 7.5 | 7.5 | 1 | 18 | 55 |
| 500 | 5 | 5 | 1 | 9 | 64 |
| 750 | 5 | 0 | 29 | 0 | 45 |
| 1,000 | 0 | 0 | 5 | 0 | 69 |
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
| valued, 15 years | not supported | supported |
| C3b, valued, headline | not supported | not supported |
| C3b, cost, headline | supported | supported |

"cost" as built charges the capital twice (capex up front plus replacement cost x fade, no residual value), so it leans towards small batteries; found after the run (PLAN.md, "H3: result").

## C1, PV 1 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,903.30 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 132.38 | 0.00 | 2,285.15 | 87.49 | 309.59 | 0.38 | 2.01 | -3,977.81 | -4,157.77 | -4,157.77 |
| 5.00 | 421.18 | 0.00 | 1,788.77 | 68.74 | 268.97 | 0.40 | 1.93 | -6,747.78 | -7,268.35 | -7,268.35 |
| 7.50 | 629.94 | 0.00 | 1,488.99 | 56.11 | 224.13 | 0.45 | 1.85 | -10,135.76 | -10,620.74 | -10,620.74 |
| 10.00 | 734.28 | 0.00 | 1,337.48 | 49.34 | 184.62 | 0.48 | 1.79 | -14,330.05 | -14,669.35 | -8,669.35 |
| 12.50 | 771.60 | 0.00 | 1,277.29 | 46.29 | 152.85 | 0.51 | 1.74 | -19,041.94 | -19,172.55 | -11,672.55 |
| 15.00 | 787.99 | 0.00 | 1,221.32 | 44.60 | 129.78 | 0.53 | 1.70 | -23,915.35 | -23,995.31 | -14,995.31 |
| 20.00 | 815.84 | 0.00 | 1,168.25 | 43.02 | 99.50 | 0.55 | 1.64 | -33,700.29 | -33,775.81 | -21,775.81 |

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
| 250 | 10 | 11.25 | 10 | 10 |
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
| none | 670 | 805 |
| valued | 590 | 760 |
| proportional | 590 | 715 |
| cost | 440 | 475 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C1, PV 1.5 kWp per MWh (74 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,771.85 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 255.59 | 0.00 | 2,087.04 | 88.57 | 326.12 | 0.43 | 2.10 | -3,026.39 | -3,687.18 | -3,687.18 |
| 5.00 | 521.30 | 0.00 | 1,535.71 | 69.35 | 285.48 | 0.46 | 2.04 | -5,974.63 | -6,448.29 | -6,448.29 |
| 7.50 | 661.90 | 0.00 | 1,204.28 | 56.67 | 239.34 | 0.50 | 1.97 | -9,889.00 | -10,210.57 | -10,210.57 |
| 10.00 | 738.58 | 0.00 | 1,028.34 | 50.34 | 198.06 | 0.54 | 1.90 | -14,296.90 | -14,545.63 | -8,545.63 |
| 12.50 | 778.66 | 0.00 | 927.03 | 47.07 | 166.32 | 0.58 | 1.85 | -18,987.37 | -19,138.05 | -11,638.05 |
| 15.00 | 802.27 | 0.00 | 891.08 | 45.36 | 141.88 | 0.60 | 1.81 | -23,805.11 | -23,924.75 | -14,924.75 |
| 20.00 | 824.68 | 0.00 | 829.55 | 43.28 | 108.78 | 0.63 | 1.76 | -33,632.06 | -33,682.19 | -21,682.19 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 7.5 | 7.5 | 7.5 |
| 500 | 5 | 5 | 5 | 5 |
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
| 250 | 10 | 10 | 10 | 10 |
| 500 | 10 | 10 | 10 | 5 |
| 750 | 5 | 10 | 0 | 0 |
| 1,000 | 0 | 0 | 0 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 840 | 840 |
| valued | 730 | 775 |
| proportional | 720 | 730 |
| cost | 530 | 530 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,690.44 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 384.69 | 161.77 | 2,387.77 | 104.86 | 242.04 | 0.34 | 1.86 | -2,029.49 | -2,326.62 | -2,326.62 |
| 5.00 | 595.71 | 365.48 | 2,131.14 | 95.66 | 220.32 | 0.35 | 1.82 | -5,400.06 | -5,699.00 | -5,699.00 |
| 7.50 | 870.97 | 559.02 | 2,017.85 | 88.64 | 194.37 | 0.35 | 1.73 | -8,274.61 | -8,843.53 | -8,843.53 |
| 10.00 | 982.17 | 729.17 | 1,976.54 | 85.21 | 169.94 | 0.35 | 1.65 | -12,415.92 | -12,711.26 | -6,711.26 |
| 12.50 | 1,015.94 | 837.80 | 1,935.23 | 82.29 | 146.22 | 0.33 | 1.56 | -17,155.16 | -17,263.77 | -9,763.77 |
| 15.00 | 1,038.36 | 891.63 | 1,901.96 | 80.20 | 127.01 | 0.31 | 1.50 | -21,982.07 | -22,071.31 | -13,071.31 |
| 20.00 | 1,069.60 | 938.29 | 1,866.62 | 78.31 | 99.65 | 0.28 | 1.40 | -31,740.87 | -31,800.90 | -19,800.90 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 10 | 10 | 10 | 7.5 |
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
| 250 | 10 | 12.5 | 10 | 10 |
| 500 | 10 | 10 | 10 | 10 |
| 750 | 10 | 10 | 10 | 2.5 |
| 1,000 | 10 | 10 | 2.5 | 0 |
| 1,250 | 0 | 0 | 0 | 0 |
| 1,500 | 0 | 0 | 0 | 0 |
| 2,000 | 0 | 0 | 0 | 0 |
| 2,500 | 0 | 0 | 0 | 0 |
| 3,000 | 0 | 0 | 0 | 0 |

Break-even price (highest price at which some capacity pays, PLN/kWh):

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 1,200 | 1,200 |
| valued | 1,070 | 1,120 |
| proportional | 1,060 | 1,060 |
| cost | 790 | 790 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).

## C3b, PV 1.5 kWp per MWh (25 households, medians; headline ageing, 10 years)

| capacity_kwh | saving_pln | battery_export_kwh | import_kwh | standby_kwh | efc_per_year | mean_soc | fade_pp_per_year | NPV none @2,000 | NPV valued @2,000 | NPV valued + PME2 @2,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 2,564.38 | 0.00 | nan | nan | nan | 0.00 | 0.00 | 0.00 |
| 2.50 | 346.78 | 79.00 | 2,200.07 | 101.29 | 273.48 | 0.34 | 1.93 | -2,322.22 | -2,578.69 | -2,578.69 |
| 5.00 | 562.46 | 138.45 | 1,643.59 | 87.24 | 250.60 | 0.36 | 1.89 | -5,656.87 | -5,946.47 | -5,946.47 |
| 7.50 | 720.87 | 203.10 | 1,444.66 | 78.75 | 213.69 | 0.38 | 1.81 | -9,433.62 | -9,844.03 | -9,844.03 |
| 10.00 | 799.96 | 229.32 | 1,368.21 | 74.97 | 177.33 | 0.38 | 1.69 | -13,822.91 | -14,033.72 | -8,033.72 |
| 12.50 | 834.78 | 266.97 | 1,339.80 | 72.15 | 150.01 | 0.36 | 1.61 | -18,554.06 | -18,679.19 | -11,179.19 |
| 15.00 | 858.95 | 286.79 | 1,320.41 | 70.97 | 129.36 | 0.34 | 1.54 | -23,367.38 | -23,472.47 | -14,472.47 |
| 20.00 | 881.13 | 334.53 | 1,281.73 | 68.80 | 100.56 | 0.32 | 1.43 | -33,196.15 | -33,237.21 | -21,237.21 |

K* by price (PLN/kWh), without PME2:

| price | none | valued | proportional | cost |
|---|---|---|---|---|
| 250 | 7.5 | 7.5 | 7.5 | 5 |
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
| 250 | 10 | 10 | 10 | 10 |
| 500 | 10 | 10 | 10 | 2.5 |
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
| valued | 960 | 960 |
| proportional | 940 | 940 |
| cost | 700 | 700 |

Share of households for which some capacity pays at market prices (1,500-3,000 PLN/kWh,
all price levels pooled): none 0% (0% with PME2), valued 0% (0% with PME2), proportional 0% (0% with PME2), cost 0% (0% with PME2).
