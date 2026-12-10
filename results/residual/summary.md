# NPV with residual value

Design registered in PLAN.md ("NPV with residual value, design") before the calculation. Accounting on the cached
runs, no new simulation. The residual value credits, at year 10, the life left above the replacement threshold
(80 % state of health), linearly at the replacement price, discounted at 5%: 70 % of the capex
per kWh in the H3 framework, v x 0.97^10 in the cost framework. Headline ageing. C1 and C1d on 74 households, C3b on the 25 of the test sample.

## Break-even battery price on the H3 sweeps (G11, median PLN/kWh)

| PV | controller | valuation | PME2 | without residual | with residual | change |
|---|---|---|---|---|---|---|
| 1 | C1 | valued | no | 590 | 600 | +10 |
| 1 | C1 | valued | yes | 760 | 810 | +50 |
| 1 | C1 | proportional | no | 590 | 600 | +10 |
| 1 | C1 | proportional | yes | 715 | 765 | +50 |
| 1 | C1d | valued | no | 660 | 710 | +50 |
| 1 | C1d | valued | yes | 855 | 965 | +110 |
| 1 | C1d | proportional | no | 660 | 720 | +60 |
| 1 | C1d | proportional | yes | 805 | 910 | +105 |
| 1 | C3b | valued | no | 1,070 | 1,100 | +30 |
| 1 | C3b | valued | yes | 1,120 | 1,180 | +60 |
| 1 | C3b | proportional | no | 1,060 | 1,080 | +20 |
| 1 | C3b | proportional | yes | 1,060 | 1,130 | +70 |
| 1.5 | C1 | valued | no | 730 | 730 | +0 |
| 1.5 | C1 | valued | yes | 775 | 795 | +20 |
| 1.5 | C1 | proportional | no | 720 | 720 | +0 |
| 1.5 | C1 | proportional | yes | 730 | 740 | +10 |
| 1.5 | C1d | valued | no | 690 | 740 | +50 |
| 1.5 | C1d | valued | yes | 805 | 890 | +85 |
| 1.5 | C1d | proportional | no | 690 | 745 | +55 |
| 1.5 | C1d | proportional | yes | 750 | 830 | +80 |
| 1.5 | C3b | valued | no | 960 | 980 | +20 |
| 1.5 | C3b | valued | yes | 960 | 1,010 | +50 |
| 1.5 | C3b | proportional | no | 940 | 950 | +10 |
| 1.5 | C3b | proportional | yes | 940 | 950 | +10 |

Households with some capacity paying at market prices, with residual value (fade valued):

| price | PME2 | controller | households with K* > 0 |
|---|---|---|---|
| 1,500 | no | C1 | 0% |
| 1,500 | no | C1d | 0% |
| 1,500 | no | C3b | 0% |
| 1,500 | yes | C1 | 0% |
| 1,500 | yes | C1d | 0% |
| 1,500 | yes | C3b | 2% |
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
| C1 G11 | 1 | without residual | -5,922 (0%) | -3,222 (0%) | -18,922 (0%) | -12,322 (0%) |
| C1 G11 | 1.5 | without residual | -6,281 (0%) | -3,581 (0%) | -19,281 (0%) | -12,681 (0%) |
| C3b G11 | 1 | without residual | -4,073 (0%) | -1,373 (8%) | -17,073 (0%) | -10,473 (0%) |
| C3b G11 | 1.5 | without residual | -5,789 (0%) | -3,089 (0%) | -18,789 (0%) | -12,189 (0%) |
| C3b-g G12 | 1 | without residual | -2,665 (8%) | 35 (52%) | -15,665 (0%) | -9,065 (0%) |
| C3b-g G12 | 1.5 | without residual | -4,030 (0%) | -1,330 (16%) | -17,030 (0%) | -10,430 (0%) |
| C1d G11 | 1 | without residual | -5,322 (0%) | -2,622 (0%) | -18,322 (0%) | -11,722 (0%) |
| C1d G11 | 1.5 | without residual | -5,967 (0%) | -3,267 (0%) | -18,967 (0%) | -12,367 (0%) |
| C1d G12 | 1 | without residual | -4,696 (0%) | -1,996 (0%) | -17,696 (0%) | -11,096 (0%) |
| C1d G12 | 1.5 | without residual | -5,183 (0%) | -2,483 (0%) | -18,183 (0%) | -11,583 (0%) |
| C1 G11 | 1 | with residual | -5,574 (0%) | -2,874 (0%) | -18,307 (0%) | -11,707 (0%) |
| C1 G11 | 1.5 | with residual | -6,122 (0%) | -3,422 (0%) | -18,924 (0%) | -12,324 (0%) |
| C3b G11 | 1 | with residual | -3,439 (0%) | -739 (24%) | -15,870 (0%) | -9,270 (0%) |
| C3b G11 | 1.5 | with residual | -5,267 (0%) | -2,567 (0%) | -17,746 (0%) | -11,146 (0%) |
| C3b-g G12 | 1 | with residual | -2,125 (8%) | 575 (64%) | -14,520 (0%) | -7,920 (0%) |
| C3b-g G12 | 1.5 | with residual | -3,560 (0%) | -860 (24%) | -16,081 (0%) | -9,481 (0%) |
| C1d G11 | 1 | with residual | -4,725 (0%) | -2,025 (4%) | -17,130 (0%) | -10,530 (0%) |
| C1d G11 | 1.5 | with residual | -5,430 (0%) | -2,730 (0%) | -17,904 (0%) | -11,304 (0%) |
| C1d G12 | 1 | with residual | -4,165 (0%) | -1,465 (4%) | -16,567 (0%) | -9,967 (0%) |
| C1d G12 | 1.5 | with residual | -4,679 (0%) | -1,979 (0%) | -17,224 (0%) | -10,624 (0%) |

Break-even battery price v*, PLN per kWh (median household):

| option | PV | NPV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|---|
| C1 G11 | 1 | without residual | 108 | 240 | 0 | 0 |
| C1 G11 | 1.5 | without residual | 72 | 188 | 0 | 0 |
| C3b G11 | 1 | without residual | 293 | 504 | 0 | 0 |
| C3b G11 | 1.5 | without residual | 121 | 259 | 0 | 0 |
| C3b-g G12 | 1 | without residual | 434 | 705 | 0 | 105 |
| C3b-g G12 | 1.5 | without residual | 297 | 510 | 0 | 0 |
| C1d G11 | 1 | without residual | 168 | 325 | 0 | 0 |
| C1d G11 | 1.5 | without residual | 103 | 233 | 0 | 0 |
| C1d G12 | 1 | without residual | 230 | 415 | 0 | 0 |
| C1d G12 | 1.5 | without residual | 182 | 345 | 0 | 0 |
| C1 G11 | 1 | with residual | 114 | 259 | 0 | 0 |
| C1 G11 | 1.5 | with residual | 73 | 197 | 0 | 0 |
| C3b G11 | 1 | with residual | 322 | 580 | 0 | 0 |
| C3b G11 | 1.5 | with residual | 128 | 287 | 0 | 0 |
| C3b-g G12 | 1 | with residual | 467 | 794 | 0 | 114 |
| C3b-g G12 | 1.5 | with residual | 318 | 564 | 0 | 0 |
| C1d G11 | 1 | with residual | 183 | 371 | 0 | 0 |
| C1d G11 | 1.5 | with residual | 112 | 263 | 0 | 0 |
| C1d G12 | 1 | with residual | 249 | 465 | 0 | 0 |
| C1d G12 | 1.5 | with residual | 195 | 384 | 0 | 0 |

## Best capacity on G11 against no battery on G11 (cost framework, fade valued)

Share of households for which some capacity pays, without and with residual value:

| controller | PV | low, without | low +PME2, without | median +PME2, without | low, with | low +PME2, with | median +PME2, with |
|---|---|---|---|---|---|---|---|
| C1 | 1 | 0% | 11% | 0% | 0% | 20% | 0% |
| C1 | 1.5 | 0% | 20% | 0% | 0% | 20% | 0% |
| C1d | 1 | 0% | 43% | 0% | 0% | 64% | 0% |
| C1d | 1.5 | 0% | 22% | 0% | 0% | 46% | 0% |
| C3b | 1 | 8% | 76% | 0% | 12% | 88% | 0% |
| C3b | 1.5 | 0% | 20% | 0% | 0% | 56% | 0% |

**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, median NPV): without residual: PV 1 -16,669 PLN, PV 1.5 -16,546 PLN; with residual: PV 1 -15,988 PLN, PV 1.5 -16,340 PLN - negative, H5 holds.
