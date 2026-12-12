# NPV with residual value

Design registered in PLAN.md ("NPV with residual value, design") before the calculation. Accounting on the cached
runs, no new simulation. The residual value credits, at year 10, the life left above the replacement threshold
(80 % state of health), linearly at the replacement price, discounted at 5%: 70 % of the capex
per kWh in the H3 framework, v x 0.97^10 in the cost framework. Headline ageing. C1 and C1d on 74 households, C3b on the 25 of the test sample.

## Break-even battery price on the H3 sweeps (G11, median PLN/kWh)

| PV | controller | valuation | PME2 | without residual | with residual | change |
|---|---|---|---|---|---|---|
| 1 | C1 | valued | no | 680 | 700 | +20 |
| 1 | C1 | valued | yes | 810 | 875 | +65 |
| 1 | C1 | proportional | no | 680 | 690 | +10 |
| 1 | C1 | proportional | yes | 755 | 815 | +60 |
| 1 | C1d | valued | no | 740 | 805 | +65 |
| 1 | C1d | valued | yes | 890 | 1,010 | +120 |
| 1 | C1d | proportional | no | 740 | 800 | +60 |
| 1 | C1d | proportional | yes | 850 | 950 | +100 |
| 1 | C3b | valued | no | 1,100 | 1,130 | +30 |
| 1 | C3b | valued | yes | 1,110 | 1,170 | +60 |
| 1 | C3b | proportional | no | 1,060 | 1,090 | +30 |
| 1 | C3b | proportional | yes | 1,060 | 1,120 | +60 |
| 1.5 | C1 | valued | no | 910 | 910 | +0 |
| 1.5 | C1 | valued | yes | 910 | 910 | +0 |
| 1.5 | C1 | proportional | no | 880 | 880 | +0 |
| 1.5 | C1 | proportional | yes | 880 | 880 | +0 |
| 1.5 | C1d | valued | no | 855 | 920 | +65 |
| 1.5 | C1d | valued | yes | 855 | 920 | +65 |
| 1.5 | C1d | proportional | no | 860 | 930 | +70 |
| 1.5 | C1d | proportional | yes | 860 | 930 | +70 |
| 1.5 | C3b | valued | no | 1,140 | 1,150 | +10 |
| 1.5 | C3b | valued | yes | 1,140 | 1,150 | +10 |
| 1.5 | C3b | proportional | no | 1,100 | 1,120 | +20 |
| 1.5 | C3b | proportional | yes | 1,100 | 1,120 | +20 |

Households with some capacity paying at market prices, with residual value (fade valued):

| price | PME2 | controller | households with K* > 0 |
|---|---|---|---|
| 1,500 | no | C1 | 0% |
| 1,500 | no | C1d | 0% |
| 1,500 | no | C3b | 2% |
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
| C1 G11 | 1 | without residual | -5,390 (0%) | -3,226 (0%) | -18,390 (0%) | -12,326 (0%) |
| C1 G11 | 1.5 | without residual | -5,406 (0%) | -5,228 (0%) | -18,406 (0%) | -18,228 (0%) |
| C3b G11 | 1 | without residual | -4,023 (0%) | -1,801 (8%) | -17,023 (0%) | -11,127 (0%) |
| C3b G11 | 1.5 | without residual | -5,198 (0%) | -4,956 (0%) | -18,198 (0%) | -17,956 (0%) |
| C3b-g G12 | 1 | without residual | -2,750 (12%) | -766 (20%) | -15,750 (0%) | -10,293 (0%) |
| C3b-g G12 | 1.5 | without residual | -3,425 (0%) | -2,772 (0%) | -16,425 (0%) | -15,305 (0%) |
| C1d G11 | 1 | without residual | -4,941 (0%) | -2,817 (4%) | -17,941 (0%) | -11,917 (0%) |
| C1d G11 | 1.5 | without residual | -5,152 (0%) | -5,001 (0%) | -18,152 (0%) | -18,001 (0%) |
| C1d G12 | 1 | without residual | -4,009 (0%) | -2,385 (4%) | -17,009 (0%) | -11,485 (0%) |
| C1d G12 | 1.5 | without residual | -4,599 (0%) | -4,096 (0%) | -17,599 (0%) | -17,096 (0%) |
| C1 G11 | 1 | with residual | -5,020 (0%) | -2,743 (0%) | -17,561 (0%) | -11,361 (0%) |
| C1 G11 | 1.5 | with residual | -5,276 (0%) | -5,040 (0%) | -18,052 (0%) | -17,802 (0%) |
| C3b G11 | 1 | with residual | -3,467 (0%) | -1,287 (8%) | -15,812 (0%) | -9,844 (0%) |
| C3b G11 | 1.5 | with residual | -4,699 (0%) | -4,561 (0%) | -17,188 (0%) | -17,071 (0%) |
| C3b-g G12 | 1 | with residual | -2,187 (20%) | -142 (48%) | -14,611 (0%) | -9,111 (0%) |
| C3b-g G12 | 1.5 | with residual | -2,817 (0%) | -2,246 (0%) | -15,318 (0%) | -14,753 (0%) |
| C1d G11 | 1 | with residual | -4,377 (0%) | -2,166 (4%) | -16,814 (0%) | -10,641 (0%) |
| C1d G11 | 1.5 | with residual | -4,672 (0%) | -4,486 (0%) | -17,192 (0%) | -16,970 (0%) |
| C1d G12 | 1 | with residual | -3,445 (0%) | -1,727 (8%) | -15,883 (0%) | -10,213 (0%) |
| C1d G12 | 1.5 | with residual | -4,108 (0%) | -3,615 (0%) | -16,593 (0%) | -16,135 (0%) |

Break-even battery price v*, PLN per kWh (median household):

| option | PV | NPV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|---|
| C1 G11 | 1 | without residual | 161 | 285 | 0 | 0 |
| C1 G11 | 1.5 | without residual | 159 | 167 | 0 | 0 |
| C3b G11 | 1 | without residual | 298 | 469 | 0 | 0 |
| C3b G11 | 1.5 | without residual | 180 | 195 | 0 | 0 |
| C3b-g G12 | 1 | without residual | 425 | 623 | 0 | 23 |
| C3b-g G12 | 1.5 | without residual | 357 | 417 | 0 | 0 |
| C1d G11 | 1 | without residual | 206 | 322 | 0 | 0 |
| C1d G11 | 1.5 | without residual | 185 | 194 | 0 | 0 |
| C1d G12 | 1 | without residual | 299 | 414 | 0 | 0 |
| C1d G12 | 1.5 | without residual | 240 | 247 | 0 | 0 |
| C1 G11 | 1 | with residual | 173 | 306 | 0 | 0 |
| C1 G11 | 1.5 | with residual | 162 | 178 | 0 | 0 |
| C3b G11 | 1 | with residual | 323 | 510 | 0 | 0 |
| C3b G11 | 1.5 | with residual | 192 | 210 | 0 | 0 |
| C3b-g G12 | 1 | with residual | 462 | 677 | 0 | 25 |
| C3b-g G12 | 1.5 | with residual | 394 | 440 | 0 | 0 |
| C1d G11 | 1 | with residual | 224 | 352 | 0 | 0 |
| C1d G11 | 1.5 | with residual | 198 | 216 | 0 | 0 |
| C1d G12 | 1 | with residual | 325 | 454 | 0 | 0 |
| C1d G12 | 1.5 | with residual | 256 | 266 | 0 | 0 |

## Best capacity on G11 against no battery on G11 (cost framework, fade valued)

Share of households for which some capacity pays, without and with residual value:

| controller | PV | low, without | low +PME2, without | median +PME2, without | low, with | low +PME2, with | median +PME2, with |
|---|---|---|---|---|---|---|---|
| C1 | 1 | 0% | 30% | 0% | 0% | 47% | 0% |
| C1 | 1.5 | 7% | 9% | 0% | 7% | 16% | 0% |
| C1d | 1 | 0% | 55% | 0% | 3% | 70% | 0% |
| C1d | 1.5 | 4% | 12% | 0% | 11% | 28% | 0% |
| C3b | 1 | 32% | 80% | 0% | 40% | 88% | 0% |
| C3b | 1.5 | 28% | 28% | 0% | 32% | 32% | 0% |

**H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, median NPV): without residual: PV 1 -15,988 PLN, PV 1.5 -15,496 PLN; with residual: PV 1 -15,304 PLN, PV 1.5 -15,275 PLN - negative, H5 holds.
