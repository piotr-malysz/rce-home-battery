# NPV with residual value

Design registered in PLAN.md ("NPV with residual value, design") before the calculation. Accounting on the cached
runs, no new simulation. The residual value credits, at year 10, the life left above the replacement threshold
(80 % state of health), linearly at the replacement price, discounted at 5%: 70 % of the capex
per kWh in the H3 framework, v x 0.97^10 in the cost framework. Headline ageing. C1 and C1d on 74 households, C3b on the 25 of the test sample.

## Break-even battery price on the H3 sweeps (G11, median PLN/kWh)

| PV | controller | valuation | PME2 | without residual | with residual | change |
|---|---|---|---|---|---|---|
| 1 | C1 | valued | no | 600 | 615 | +15 |
| 1 | C1 | valued | yes | 750 | 810 | +60 |
| 1 | C1 | proportional | no | 600 | 615 | +15 |
| 1 | C1 | proportional | yes | 690 | 745 | +55 |
| 1 | C1d | valued | no | 670 | 730 | +60 |
| 1 | C1d | valued | yes | 835 | 945 | +110 |
| 1 | C1d | proportional | no | 680 | 740 | +60 |
| 1 | C1d | proportional | yes | 780 | 880 | +100 |
| 1 | C3b | valued | no | 1,020 | 1,050 | +30 |
| 1 | C3b | valued | yes | 1,030 | 1,090 | +60 |
| 1 | C3b | proportional | no | 1,000 | 1,020 | +20 |
| 1 | C3b | proportional | yes | 1,000 | 1,030 | +30 |
| 1.5 | C1 | valued | no | 760 | 760 | +0 |
| 1.5 | C1 | valued | yes | 760 | 760 | +0 |
| 1.5 | C1 | proportional | no | 750 | 750 | +0 |
| 1.5 | C1 | proportional | yes | 750 | 750 | +0 |
| 1.5 | C1d | valued | no | 715 | 780 | +65 |
| 1.5 | C1d | valued | yes | 715 | 780 | +65 |
| 1.5 | C1d | proportional | no | 715 | 775 | +60 |
| 1.5 | C1d | proportional | yes | 715 | 775 | +60 |
| 1.5 | C3b | valued | no | 950 | 960 | +10 |
| 1.5 | C3b | valued | yes | 950 | 960 | +10 |
| 1.5 | C3b | proportional | no | 930 | 940 | +10 |
| 1.5 | C3b | proportional | yes | 930 | 940 | +10 |

Households with some capacity paying at market prices, with residual value (fade valued):

| price | PME2 | controller | households with K* > 0 |
|---|---|---|---|
| 1,500 | no | C1 | 0% |
| 1,500 | no | C1d | 0% |
| 1,500 | no | C3b | 0% |
| 1,500 | yes | C1 | 0% |
| 1,500 | yes | C1d | 0% |
| 1,500 | yes | C3b | 0% |
| 3,000 | no | C1 | 0% |
| 3,000 | no | C1d | 0% |
| 3,000 | no | C3b | 0% |
| 3,000 | yes | C1 | 0% |
| 3,000 | yes | C1d | 0% |
| 3,000 | yes | C3b | 0% |

## 10 kWh against the cheapest tariff without a battery (cost framework, fade proportional)

Median NPV, PLN (share of households for which it pays):

| option | PV | NPV | low | low +PME2 | median | median +PME2 |
|---|---|---|---|---|---|---|
| C1 G11 | 1 | without residual | -5,866 (0%) | -3,876 (0%) | -18,866 (0%) | -12,976 (0%) |
| C1 G11 | 1.5 | without residual | -6,216 (0%) | -5,774 (0%) | -19,216 (0%) | -18,774 (0%) |
| C3b G11 | 1 | without residual | -4,242 (0%) | -2,448 (4%) | -17,242 (0%) | -11,573 (0%) |
| C3b G11 | 1.5 | without residual | -5,862 (0%) | -5,452 (0%) | -18,862 (0%) | -18,452 (0%) |
| C3b-g G12 | 1 | without residual | -2,445 (8%) | -638 (32%) | -15,445 (0%) | -10,112 (0%) |
| C3b-g G12 | 1.5 | without residual | -3,946 (0%) | -3,381 (0%) | -16,946 (0%) | -15,918 (0%) |
| C1d G11 | 1 | without residual | -5,259 (0%) | -3,363 (0%) | -18,259 (0%) | -12,463 (0%) |
| C1d G11 | 1.5 | without residual | -5,909 (0%) | -5,726 (0%) | -18,909 (0%) | -18,726 (0%) |
| C1d G12 | 1 | without residual | -4,626 (0%) | -2,700 (4%) | -17,626 (0%) | -11,800 (0%) |
| C1d G12 | 1.5 | without residual | -5,102 (0%) | -4,966 (0%) | -18,102 (0%) | -17,966 (0%) |
| C1 G11 | 1 | with residual | -5,549 (0%) | -3,436 (0%) | -18,232 (0%) | -11,953 (0%) |
| C1 G11 | 1.5 | with residual | -6,060 (0%) | -5,700 (0%) | -18,868 (0%) | -18,626 (0%) |
| C3b G11 | 1 | with residual | -3,811 (0%) | -1,854 (4%) | -16,200 (0%) | -10,486 (0%) |
| C3b G11 | 1.5 | with residual | -5,447 (0%) | -5,011 (0%) | -17,956 (0%) | -17,682 (0%) |
| C3b-g G12 | 1 | with residual | -1,931 (12%) | -25 (40%) | -14,351 (0%) | -8,778 (0%) |
| C3b-g G12 | 1.5 | with residual | -3,485 (0%) | -2,742 (0%) | -16,014 (0%) | -15,599 (0%) |
| C1d G11 | 1 | with residual | -4,662 (0%) | -2,741 (4%) | -17,070 (0%) | -11,218 (0%) |
| C1d G11 | 1.5 | with residual | -5,391 (0%) | -5,247 (0%) | -17,843 (0%) | -17,767 (0%) |
| C1d G12 | 1 | with residual | -4,062 (0%) | -2,077 (4%) | -16,487 (0%) | -10,554 (0%) |
| C1d G12 | 1.5 | with residual | -4,624 (0%) | -4,429 (0%) | -17,145 (0%) | -16,892 (0%) |

Break-even battery price v*, PLN per kWh (median household):

| option | PV | NPV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|---|
| C1 G11 | 1 | without residual | 113 | 207 | 0 | 0 |
| C1 G11 | 1.5 | without residual | 78 | 93 | 0 | 0 |
| C3b G11 | 1 | without residual | 276 | 400 | 0 | 0 |
| C3b G11 | 1.5 | without residual | 114 | 131 | 0 | 0 |
| C3b-g G12 | 1 | without residual | 456 | 627 | 0 | 27 |
| C3b-g G12 | 1.5 | without residual | 305 | 333 | 0 | 0 |
| C1d G11 | 1 | without residual | 174 | 269 | 0 | 0 |
| C1d G11 | 1.5 | without residual | 109 | 126 | 0 | 0 |
| C1d G12 | 1 | without residual | 237 | 359 | 0 | 0 |
| C1d G12 | 1.5 | without residual | 190 | 194 | 0 | 0 |
| C1 G11 | 1 | with residual | 117 | 216 | 0 | 0 |
| C1 G11 | 1.5 | with residual | 79 | 98 | 0 | 0 |
| C3b G11 | 1 | with residual | 298 | 435 | 0 | 0 |
| C3b G11 | 1.5 | with residual | 121 | 154 | 0 | 0 |
| C3b-g G12 | 1 | with residual | 489 | 697 | 0 | 31 |
| C3b-g G12 | 1.5 | with residual | 326 | 356 | 0 | 0 |
| C1d G11 | 1 | with residual | 190 | 303 | 0 | 0 |
| C1d G11 | 1.5 | with residual | 118 | 137 | 0 | 0 |
| C1d G12 | 1 | with residual | 258 | 397 | 0 | 0 |
| C1d G12 | 1.5 | with residual | 205 | 206 | 0 | 0 |

## Best capacity on G11 against no battery on G11 (cost framework, fade valued)

Share of households for which some capacity pays, without and with residual value:

| controller | PV | low, without | low +PME2, without | median +PME2, without | low, with | low +PME2, with | median +PME2, with |
|---|---|---|---|---|---|---|---|
| C1 | 1 | 0% | 5% | 0% | 0% | 15% | 0% |
| C1 | 1.5 | 0% | 0% | 0% | 0% | 0% | 0% |
| C1d | 1 | 0% | 38% | 0% | 0% | 61% | 0% |
| C1d | 1.5 | 0% | 0% | 0% | 1% | 3% | 0% |
| C3b | 1 | 8% | 68% | 0% | 8% | 88% | 0% |
| C3b | 1.5 | 0% | 0% | 0% | 0% | 0% | 0% |

**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, median NPV): without residual: PV 1 -16,559 PLN, PV 1.5 -16,503 PLN; with residual: PV 1 -15,906 PLN, PV 1.5 -16,296 PLN - negative, H5 holds.
