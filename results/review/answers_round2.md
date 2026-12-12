# Second review of 2026-12-12: answers to the 19 points

Checked against the code at commit e6fc0c6 and, for points 5, 6, 8 and 9, by a run on the five test-sample households
of the first review's checks (h01, h26, h40, h50, h59; PV 1.0; 10 kWh; median device; headline ageing):
`analysis/review2_checks.py`, `results/review/checks_round2.json`.

**Status, 2026-12-13:** points 1-6, 9-13 and 16-18 are corrected and every result is rerun (PLAN.md, "Second corrections,
design" and "result"; `results/review/before_after_round2.md`). The source search done with these points in mind found
three more settlement errors, also corrected: balancing is hourly, a month's deposit is usable only from the next
month, and the capacity charge follows the year's grid import (`results/review/sources_round2.md`). With all of it,
C3b gains +272 [+124] PLN/yr over C1 (was +274 [+156]): the reserve fix adds about 80, the capacity charge takes about
as much back. The round-1 explanation through deposit values stays withdrawn.

## Summary

| # | Point | Verdict | Size | Results affected |
|---|---|---|---|---|
| 1 | `rcebat demo` raises UnboundLocalError | bug, confirmed | demo only | none |
| 2 | `review_checks.py` resets the hull switch to False | bug in the script now | script of the first review | none published |
| 3 | its netting diagnostics are zero now | bug in the script now | as 2 | none published |
| 4 | caches not invalidated | risk real, did not occur | - | none: all caches are new |
| 5 | MPC reserve counts exports of the whole horizon | **bug, confirmed** | **C3b +68 to +130 PLN/yr (median +69)** | C3, C3b, C4, C5; not C3b-g |
| 6 | C* passes chosen by bill alone | design, confirmed | 0 to +29 PLN/yr (2 of 5 households) | every C* |
| 7 | development scripts use the old floor, battery and lambda | intended, documented | - | none |
| 8 | battery export before PV under the export cap | confirmed in code | under 2 kWh/yr curtailed; no step charges and exports | none in practice |
| 9 | negative monthly energy cost goes into the deposit | bug, confirmed | months of -1 to -9 PLN in 4 of 5 households (dynamic, C*-g) | dynamic tariff, a few PLN |
| 10 | `settle` does not check NaN | robustness | none occurs | none |
| 11 | incomplete PSE days pass | robustness | all 852 days complete | none |
| 12 | no guard for a window starting at 0 | robustness | windows start after 2 months | none |
| 13 | NaN in `NpvTable.optimum` | robustness | every sweep complete | none |
| 14 | open half-cycle left out | agreed, negligible | - | none |
| 15 | load fallback uses days 0-7 | agreed, warm-up only | - | none |
| 16 | `kse_fundamentals` cannot parse "02a" | agreed; function unused | - | none |
| 17 | `deposit_shadow_price` ignores the refund base flag | agreed | demo only | none |
| 18 | `lcos_check.py` subsidy without eligibility | agreed | exploratory check of 2026-12-09 | none in the paper |
| 19 | Stoen energy without excise | intended | the code notes E.ON's prices include excise | none |

## Details

**4. The caches were new.** Before the rerun all `data/cache_*` were moved to `data/_before_review/` (2026-12-11, about
08:50). All 698 cache files in `data/cache_*` were written after 09:11 that day, after the corrections were committed
(49115d3). `data/dev_inputs.pkl` (08:50) equals a rebuild with the current code for all 74 households.
`data/htw/htw_15min_kwh.csv.gz` is the resampled HTW data, which no correction touched. The point stands as a risk:
cache keys hold no code or configuration version, and `rerun_all.sh` clears nothing.

**5. Confirmed, and it is the largest effect found.** `reserve = e_min + plan[j+1:, DIS_EXP].sum() / eta` holds back
every export planned to the end of tomorrow, including energy that tomorrow's PV would supply, so on many nights the
battery does not serve the house. Counting only the exports planned before the next planned charge
(`mpc.RESERVE_UNTIL_CHARGE = True`) raises C3b's net value by +68, +85, +68, +69 and +130 PLN/yr (median +69): the bill
falls by 49-112 PLN and battery export falls by 90-150 kWh a year. This is about the 70 PLN/yr that C3b lost in the
corrections. The explanation given then (deposit values from C1's ledger) is therefore at least incomplete: the lower
export floor plans more exports, which the over-sized reserve turned into more nights of grid import. C3b-g never
plans battery exports, so its reserve is e_min and it is unaffected; the headline G12 results stand.

**6. Confirmed.** Choosing the pass with the lowest bill plus headline ageing instead of the lowest bill changes C* in
two of five households (+29 and +26 PLN/yr net), none in the other three.

**8. Confirmed in the code, negligible in the runs.** Battery export while PV is curtailed: 0-43 quarter-hours a year,
1.0-1.8 kWh of PV curtailed. Steps with PV charging and battery export together: none.

**9. Confirmed.** On the dynamic tariff, grid-charging perfect foresight has months with a negative energy cost (-1 to
-9 PLN) in four of five households; `settle` adds that amount to the oldest deposit lot instead of crediting it.

**7.** The development scripts reproduce the selections as they were made; PLAN.md ("Corrections after the review,
design") states that those selections were kept and not re-run under the corrections.

## Proposed fixes

- Code with results: 5 (reserve until the next planned charge), 6 (C* passes by bill plus headline ageing), 9 (a
  negative energy cost credited, not deposited). Reruns: C3, C3b, C4, C5 everywhere they appear (stage 2, C3b test,
  H3 C3b sweep, spread, tariffs, operators G11, low-wear cost reruns), every C* (stage 1, spread, tariffs), the
  dynamic tariff; then costs, residual and the comparisons. C1, C1d and C3b-g results do not change except through C*.
- Without results: 1, 2, 3, 10, 11 (exact row count, no caching of empty replies), 12, 13, 16, 17, 18; a code and
  configuration fingerprint in every cache key, and `rerun_all.sh` refusing caches without it (4).
- Text: the claim that C3b lost 70 PLN/yr because of its deposit values is withdrawn until the rerun.
