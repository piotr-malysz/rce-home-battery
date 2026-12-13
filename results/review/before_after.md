# Before and after the corrections of 2026-12-11

Before: commit 5d49f91 (results as published until 2026-12-11). After: the reruns with the corrections in PLAN.md, "Corrections after the review, design". Medians over households, PLN per year, headline ageing (naumann_lfp lab), median device, 10 kWh, G11.

## Controllers

|  | PV | C1 net (74) | C* - C1 (74) | C2 - C1 (74) | C3 - C1 | C3b - C1 | C3b share of C* gain | C4 - C3b | C5 - C3b | C1d - C1 | C* forfeits |
|---|---|---|---|---|---|---|---|---|---|---|---|
| before | 1 | -522 | +391 | +276 | +135 | +345 | 88% | -28 | +14 | +183 | 433 |
| after | 1 | -513 | +403 | +247 | +195 | +274 | 72% | -20 | +24 | +184 | 691 |
| before | 1.5 | -615 | +267 | +38 | +37 | +213 | 74% | -37 | +18 | +177 | 1,326 |
| after | 1.5 | -606 | +263 | +12 | +30 | +156 | 55% | -28 | +23 | +177 | 1,485 |

C\* - C1 and C2 - C1 over all 74 households; the rest over the 25-household test sample.

## H3: break-even battery price

Before:

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 670 | 805 |
| valued | 590 | 760 |
| proportional | 590 | 715 |
| cost | 440 | 475 |

After:

| valuation | without PME2 | with PME2 |
|---|---|---|
| none | 685 | 780 |
| valued | 600 | 750 |
| proportional | 600 | 690 |
| cost | 450 | 470 |


## Tariffs: best option

Before:

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -428 | 490 | 700 |
| G12 | C3b-g | -227 | 630 | 900 |
| dynamic | C3b-g | -562 | 470 | 670 |

After:

| tariff | best causal controller | net gain vs cheapest, median | break-even, PLN/kWh | with PME2 |
|---|---|---|---|---|
| G11 | C3b | -483 | 470 | 590 |
| G12 | C3b-g | -205 | 650 | 820 |
| dynamic | C3b-g | -533 | 490 | 630 |


## Operators

Before:

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,662 | 1,370 | 289 | 100% |
| Tauron | 1,321 | 1,129 | 192 | 100% |
| Enea | 1,322 | 1,133 | 182 | 100% |
| Energa | 1,656 | 1,384 | 272 | 100% |
| Stoen | 1,291 | 1,068 | 223 | 100% |

After:

| operator | G11 bill | G12 bill | G12 saves | G12 cheaper for |
|---|---|---|---|---|
| PGE | 1,661 | 1,368 | 289 | 100% |
| Tauron | 1,320 | 1,127 | 193 | 100% |
| Enea | 1,320 | 1,131 | 187 | 100% |
| Energa | 1,654 | 1,385 | 273 | 100% |
| Stoen | 1,290 | 1,067 | 224 | 100% |


## Costs: break-even battery price

Before:

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 108 | 240 | 0 | 0 |
| C1 G11 | 1.5 | 72 | 188 | 0 | 0 |
| C3b G11 | 1 | 293 | 504 | 0 | 0 |
| C3b G11 | 1.5 | 121 | 259 | 0 | 0 |
| C3b-g G12 | 1 | 434 | 705 | 0 | 105 |
| C3b-g G12 | 1.5 | 297 | 510 | 0 | 0 |
| C3b G11, low wear | 1 | 283 | 490 | 0 | 0 |
| C3b G11, low wear | 1.5 | 104 | 234 | 0 | 0 |
| C3b-g G12, low wear | 1 | 440 | 715 | 0 | 115 |
| C3b-g G12, low wear | 1.5 | 299 | 512 | 0 | 0 |

After:

| option | PV | F 2,000 | F 2,000 +PME2 | F 8,000 | F 8,000 +PME2 |
|---|---|---|---|---|---|
| C1 G11 | 1 | 113 | 207 | 0 | 0 |
| C1 G11 | 1.5 | 78 | 93 | 0 | 0 |
| C3b G11 | 1 | 276 | 400 | 0 | 0 |
| C3b G11 | 1.5 | 114 | 131 | 0 | 0 |
| C3b-g G12 | 1 | 456 | 627 | 0 | 27 |
| C3b-g G12 | 1.5 | 305 | 333 | 0 | 0 |
| C3b G11, low wear | 1 | 276 | 400 | 0 | 0 |
| C3b G11, low wear | 1.5 | 114 | 132 | 0 | 0 |
| C3b-g G12, low wear | 1 | 460 | 635 | 0 | 35 |
| C3b-g G12, low wear | 1.5 | 307 | 333 | 0 | 0 |


## Costs: 10 kWh options

Before:

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,922 (0%) | -3,222 (0%) | -18,922 (0%) | -12,322 (0%) | -28,922 (0%) | -20,922 (0%) |
| C1 G11 | 1.5 | -6,281 (0%) | -3,581 (0%) | -19,281 (0%) | -12,681 (0%) | -29,281 (0%) | -21,281 (0%) |
| C3b G11 | 1 | -4,073 (0%) | -1,373 (8%) | -17,073 (0%) | -10,473 (0%) | -27,073 (0%) | -19,073 (0%) |
| C3b G11 | 1.5 | -5,789 (0%) | -3,089 (0%) | -18,789 (0%) | -12,189 (0%) | -28,789 (0%) | -20,789 (0%) |
| C3b-g G12 | 1 | -2,665 (8%) | 35 (52%) | -15,665 (0%) | -9,065 (0%) | -25,665 (0%) | -17,665 (0%) |
| C3b-g G12 | 1.5 | -4,030 (0%) | -1,330 (16%) | -17,030 (0%) | -10,430 (0%) | -27,030 (0%) | -19,030 (0%) |
| C3b G11, low wear | 1 | -4,172 (0%) | -1,472 (8%) | -17,172 (0%) | -10,572 (0%) | -27,172 (0%) | -19,172 (0%) |
| C3b G11, low wear | 1.5 | -5,961 (0%) | -3,261 (0%) | -18,961 (0%) | -12,361 (0%) | -28,961 (0%) | -20,961 (0%) |
| C3b-g G12, low wear | 1 | -2,597 (8%) | 103 (56%) | -15,597 (0%) | -8,997 (0%) | -25,597 (0%) | -17,597 (0%) |
| C3b-g G12, low wear | 1.5 | -4,014 (0%) | -1,314 (16%) | -17,014 (0%) | -10,414 (0%) | -27,014 (0%) | -19,014 (0%) |

After:

| option | PV | low | low +PME2 | median | median +PME2 | high | high +PME2 |
|---|---|---|---|---|---|---|---|
| C1 G11 | 1 | -5,866 (0%) | -3,876 (0%) | -18,866 (0%) | -12,976 (0%) | -28,866 (0%) | -21,576 (0%) |
| C1 G11 | 1.5 | -6,216 (0%) | -5,774 (0%) | -19,216 (0%) | -18,774 (0%) | -29,216 (0%) | -28,774 (0%) |
| C3b G11 | 1 | -4,242 (0%) | -2,448 (4%) | -17,242 (0%) | -11,573 (0%) | -27,242 (0%) | -20,173 (0%) |
| C3b G11 | 1.5 | -5,862 (0%) | -5,452 (0%) | -18,862 (0%) | -18,452 (0%) | -28,862 (0%) | -28,452 (0%) |
| C3b-g G12 | 1 | -2,445 (8%) | -638 (32%) | -15,445 (0%) | -10,112 (0%) | -25,445 (0%) | -18,845 (0%) |
| C3b-g G12 | 1.5 | -3,946 (0%) | -3,381 (0%) | -16,946 (0%) | -15,918 (0%) | -26,946 (0%) | -25,918 (0%) |
| C3b G11, low wear | 1 | -4,241 (0%) | -2,445 (4%) | -17,241 (0%) | -11,572 (0%) | -27,241 (0%) | -20,172 (0%) |
| C3b G11, low wear | 1.5 | -5,856 (0%) | -5,446 (0%) | -18,856 (0%) | -18,446 (0%) | -28,856 (0%) | -28,446 (0%) |
| C3b-g G12, low wear | 1 | -2,401 (8%) | -596 (32%) | -15,401 (0%) | -10,121 (0%) | -25,401 (0%) | -18,786 (0%) |
| C3b-g G12, low wear | 1.5 | -3,932 (0%) | -3,382 (0%) | -16,932 (0%) | -15,913 (0%) | -26,932 (0%) | -25,913 (0%) |


## H5

Before: **H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,669 PLN, PV 1.5: -16,546 PLN - negative, H5 holds.

After: **H5 re-read** (C1, G11, 10 kWh, median cost, no subsidy, 74 households): median NPV PV 1: -16,559 PLN, PV 1.5: -16,503 PLN - negative, H5 holds.

## Hypotheses

| | before | after |
|---|---|---|
| H1, C4 - C1, PV 1.0 | +316 (63 to 599), supported | +246 (52 to 491), supported |
| H1, C4 - C1, PV 1.5 | +162 (13 to 339), supported | +127 (-53 to 278), not supported |
| H2, C4 - C3b | -27 [-37], not supported | -20 [-28], not supported |
| H3 | reversed at PV 1.0, not supported at 1.5 | the same |
| H4, calendar share (headline) | 0.73 | 0.73 |
| H5, NPV, median-load household | -14,375 | -14,311 |
| H6, C5 - C3b | +14 [+18] | +24 [+23] |

Intervals: weekly block bootstrap (after: weeks drawn within their season).

## Why C3b gains less

With its export floor at the import price (no wear), C3b exports 1,086 kWh a year from the battery at PV 1.0 (727
before) and forfeits 560 PLN of deposit (496 before). It plans with the deposit values of C1's ledger, which never
overflows at PV 1.0 (lambda = 1), so it does not see that its own exports overflow the deposit. The old floor,
0.19 PLN/kWh higher, held exports back and made up for that by accident. The consistent fix is deposit learning on
C3b's own ledger of the development year; it needs the development protocol again (PLAN.md, "Corrections after the
review: result").
