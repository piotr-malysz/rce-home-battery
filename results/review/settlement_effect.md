# Settlement corrections one at a time

Second corrections (PLAN.md, "Second corrections, design"): what each settlement correction does on its own. Five
households of the review checks, PV 1.0, 10 kWh, median device, G11, headline ageing. C0, C1, C3b (export floor at
the import price) and C* under five settlements: round 1 (netting per quarter-hour, deposit usable from the export
month, no capacity charge), hourly balancing only, next-month deposit only, capacity charge tiers only, and all three
(round 2). The planners' export price follows the netting (hourly mean under hourly balancing); deposit values are
re-learnt under each settlement. The MPC reserve fix is on throughout.

Medians over the five households, PLN/yr (bill: steady-state cash; net value: saving over C0 minus headline ageing).

| settlement | controller | bill | net value | forfeited | import kWh | export kWh |
|---|---|---|---|---|---|---|
| round 1 | C0 | 1,390 | - | 0 | 2,661 | 3,504 |
| round 1 | C1 | 643 | -499 | 0 | 1,034 | 1,547 |
| round 1 | C3b | 413 | -209 | 605 | 1,870 | 2,393 |
| round 1 | C* | 283 | -143 | 592 | 1,376 | 1,857 |
| hourly balancing only | C0 | 1,379 | - | 0 | 2,640 | 3,477 |
| hourly balancing only | C1 | 641 | -507 | 0 | 1,034 | 1,547 |
| hourly balancing only | C3b | 432 | -225 | 525 | 1,826 | 2,358 |
| hourly balancing only | C* | 301 | -172 | 508 | 1,363 | 1,844 |
| next-month deposit only | C0 | 1,390 | - | 0 | 2,661 | 3,504 |
| next-month deposit only | C1 | 643 | -499 | 0 | 1,034 | 1,547 |
| next-month deposit only | C3b | 360 | -165 | 552 | 1,870 | 2,393 |
| next-month deposit only | C* | 290 | -156 | 627 | 1,508 | 1,992 |
| capacity charge only | C0 | 1,643 | - | 0 | 2,661 | 3,504 |
| capacity charge only | C1 | 795 | -398 | 0 | 1,034 | 1,547 |
| capacity charge only | C3b | 667 | -209 | 605 | 1,870 | 2,393 |
| capacity charge only | C* | 537 | -128 | 592 | 1,376 | 1,857 |
| all three (round 2) | C0 | 1,633 | - | 0 | 2,640 | 3,477 |
| all three (round 2) | C1 | 793 | -406 | 0 | 1,034 | 1,547 |
| all three (round 2) | C3b | 638 | -182 | 474 | 1,826 | 2,358 |
| all three (round 2) | C* | 554 | -140 | 566 | 1,478 | 1,962 |
