# Review of 2026-12-11: answers to the 33 questions

**Status 2026-12-12:** every fix listed below was applied in the main pipeline (PLAN.md, "Corrections after the
review, design", registered before any rerun) and every result was rerun once (`analysis/rerun_all.sh`). The
consistent export floor and the marginal wear became corrections of the controllers rather than new variants. Before
and after: `results/review/before_after.md`. The conclusions hold; the largest change is C3b's gain over C1, down
from +345 to +274 PLN/yr at PV 1.0, because its deposit values come from C1's ledger (see there). The numbers in the
answers below describe the code before the corrections.

Each answer was checked against the code, the cached data or a new computation. Numbers marked *checks* come from
`analysis/review_checks.py` (five test-sample households h01, h26, h40, h50, h59; PV 1.0; G11; headline Naumann
model; median device), written to `results/review/checks.json` and `household_*.json`. The solver comparison is in
`results/review/solver_check.json`. The fix plan is registered in PLAN.md ("Review of 2026-12-11") before any rerun.

Verdicts: **bug** (code does something it should not), **design** (a modelling choice that is inconsistent or
not causal), **text** (a claim in PLAN or the draft that is wrong or needs a label), **ok** (no error found),
**limit** (a real limitation, to state).

## Summary

| # | Topic | Verdict | Size on results | Fix |
|---|---|---|---|---|
| 1 | LP hull forbids discharge when deficit > battery power | bug | C\* +2 to +13 PLN/yr at 2.5 kWh, under 1 at 10 kWh; C3b under 2 | cap the deficit at P in the hull (switch added) |
| 2 | C3/C3b/C4/C5 do not cover the house then | bug (same) | as 1 | as 1 |
| 3 | C\* and C3b at 2.5–7.5 kWh | C3b ok; C\* low | C\* understated (1 and 8) | as 1 and 8 |
| 4 | Average fade per EFC used as marginal wear cost | design | NPV moved under 100 PLN when wear was halved | marginal wear as new variant |
| 5 | C5 calendar cost a derivative, cycle cost an average | design | small | as 4 |
| 6 | Export floor import + wear | design | not measured | floor at import price as new variant |
| 7 | C\* as upper bound | text + design | C3b at 99–103 % of C\* in the spread run | call it a benchmark; fix 8 |
| 8 | C\* deposit iteration converges in two plans | bug | oscillates; published C\* 0–57 PLN/yr worse than its best pass (median 47) | keep the best of five passes |
| 9 | "X % of C\*" shares | text | overstated (h26: 72 % → 63 %) | recompute after 8 |
| 10 | Standby always full-price import | design | 15–32 kWh/yr overlaps PV export | net per quarter-hour |
| 11 | Registered quarter-hour netting not implemented | bug | bill 5–17 PLN/yr lower with netting; differences ±6 | implement |
| 12 | RCE row order without `$orderby` | ok (fragile) | none in cached data | validate labels |
| 13 | λ from C1's same-year ledger | design (non-causal) | none at PV 1.0; all 74 households at PV 1.5 | causal λ |
| 14 | g_ref from C3b's test mean SoC | design (non-causal) | about 3 PLN/yr | take it from the development period |
| 15 | Hourly Open-Meteo PV as "actual" PV | limit | unknown sign on control value | label as modelled PV |
| 16 | −1 h temperature shift | minor | under 0.3 % of PV | midpoint temperature |
| 17 | Weekly bootstrap mixes seasons, fixes ageing | design | widens or narrows by season | seasonal strata |
| 18 | 336–361 or 91–629 | text | — | report both, labelled |
| 19 | Pre-registration claims | text | — | correct the wording |
| 20 | "Loses 86–362" without model label | text | — | add the label |
| 21 | 15-year variant without residual value | design | 15-year NPV better by 1,300–3,000 PLN; still negative | credit residual |
| 22 | Break-evens from two frameworks | text | — | label each |
| 23 | 2.2× power rule not enforced | design | 20 kWh: 37 of 74 households at PV 1.0 | cap the power |
| 24 | Legal sources | text | — | cite; keep two items open |
| 25 | "Dynamic tariff dearest" | text | conditional | qualify; check RCE against day-ahead |
| 26 | Dynamic tariff planned on quarter-hours, billed hourly | design | small (within-hour spread 0.03 PLN/kWh) | plan on hourly means |
| 27 | PME2 cap | text; new eligibility rule missing | 10 kWh ineligible for 26 of 74 (PV 1.0) and 61 of 74 (PV 1.5) | apply the rule |
| 28 | `previous_dayN` availability | mostly ok | worst case about 1 h early | sensitivity with a later availability |
| 29 | −19 % day-1 bias | open | — | test with a fixed model |
| 30 | Caches from current code | ok for the one job checked | 0.0 PLN difference | check one job per cache |
| 31 | highspy not locked | design | 0.12 PLN on one household-year | lock highspy, run the test in CI |
| 32 | Leap-year shift in steady state | design | −5.9 to +0.1 PLN/yr | calendar-year shift |
| 33 | Open balance valued at 0.30 instead of 0.24 | bug | none published (`demo` only) | fixed in this commit |

## Answers

**1. Bug.** In `_lp_window` the house-first row is `d·dis_exp − (P − d)·dis_load ≤ 0` with d the house deficit
and P the battery's energy per step. When d > P the coefficient of dis_load is positive, so the row forces both
dis_load and dis_exp to zero: the battery may not serve the house at all in that quarter-hour, although it could
cover P of it. C\* sees the actual load; the MPC plans see the seven-day mean load. Across the 74 households at
PV 1.0 the median share of quarter-hours with d > P is 4.5 % at 2.5 kWh (0.5C), holding 30 % of the deficit
energy; 0.8 % at 5 kWh, 0.1 % at 7.5 kWh and 0.01 % at 10 kWh. On the planner's forecast load it is 1.7 % at
2.5 kWh and 0 above. Effect of capping d at P (*checks*, net of ageing, PLN/yr): C\* +1.8 to +13.1 at 2.5 kWh
(median +4.0) and 0.0 to +0.8 at 10 kWh; C3b −0.0 to +1.6 at 2.5 kWh and 0.0 at 10 kWh. The fix is in
`controllers.py` behind `CAP_DEFICIT_IN_HULL` (False keeps the published behaviour until the rerun).

**2. Not intended; the same bug.** The executor covers the house only if the plan has dis_load > 0 or the
planned deficit is zero (`mpc.py`), so a zero dis_load from the hull also stops the device. `plant.execute`
follows the plan the same way for C\*.

**3. C3b yes, C\* too low.** C3b moves by under 2 PLN/yr with the fix. C\* at small sizes is understated by a few
PLN from question 1 and by the oscillation in question 8, so C\*'s values there are not maxima and the C3b
shares of C\* are too high.

**4. Confirmed.** `cycle_fade_per_efc` (2.55e-5) is the ten-year average fade per equivalent full cycle, taken as
fleet median from `results/fieldcheck/fade.csv`. Under a √FEC law the marginal fade of the next cycle is about half
the average at constant use, more for deep cycles; 0.58 is plausible. The low-wear run (wear cost halved) moved
the median NPV by under 100 PLN, so the conclusions are robust, but the controllers over-price cycling.

**5. Confirmed inconsistency.** C5 prices calendar ageing by the derivative of the square-root law (factor 1/2)
and cycling by the average. Both should be marginal.

**6. Confirmed.** Energy in the battery is discharged either way, to the grid now or to the house later, so the
discharge wear and loss are paid in both cases and cancel. The consistent floor is the import price avoided later,
not import + wear. The floor (1.21 PLN/kWh, C2's threshold) was chosen on the development period by a registered
rule, so it is a tuned heuristic, not a derived one, and the draft should say so.

**7. No, C\* is not an upper bound.** It plans on monthly constant deposit values (linear λ), leaves device losses
and standby outside the LP, plans one day with one day of lookahead, and carries the bugs in 1 and 8. Evidence:
in stage 1 the median C\* forfeits 433.5 PLN/yr of deposit at PV 1.0 (C1: 0) and 1,326 at PV 1.5 (C1: 426), with 6
and 7.5 months export-capped; in the spread run at PV 1.5 C3b reaches 99 % (75 % spread) and 103 % (50 %) of C\*'s
gain. Draft line "That bounds what any causal controller can add" is wrong and goes.

**8. No.** In all five households the deposit values oscillate between two plans (months with λ < 1 per pass:
0, 6, 5, 6, 5, 6). The published C\* keeps the second plan. Yearly cost by pass, h01: 212.8, 267.5, 244.9, 267.5,
244.9 PLN; the published plan is the 267.5 one. Published C\* minus its best pass: +54.7, +43.6, +56.7, +47.3 and
0.0 PLN/yr (h59, where the second plan is the best). So the published C\* is about 47 PLN/yr (median) short of
what the same LP reaches.

**9. Overstated.** With the best pass, h26's C3b share of C\*'s gain over C1 at 10 kWh falls from 72 % to 63 %.
The shares are relative to a benchmark, not to a maximum, and need recomputing.

**10 and 11. Confirmed: no netting.** `grid_flows` books import = house import + grid charging + standby and
export = PV + battery export, and `settle` bills them gross, although PLAN registered netting per quarter-hour as
the main run. Size (*checks*, 10 kWh): 11–21 % of quarter-hours have both import and export; netting would lower
the yearly bill by 10–13 PLN for C1, 7–9 for C\* and 5–17 for C3b; standby that overlaps PV export is 15–32 kWh a
year. Differences between controllers move by under 6 PLN/yr.

**12. No error in the data used.** All 852 cached days are in chronological order; the only rows whose string
labels sort out of order are on the three autumn DST days ("02a"), and those are placed by position on purpose.
The order is not guaranteed by the API call, though: add a label check (the hour in `dtime` must match the
computed start) and `$orderby` on the next fetch.

**13. Confirmed non-causal.** λ_m for C3/C3b/C4/C5 comes from C1's ledger for the scored year. At PV 1.0 C1
forfeits no deposit in any of the 74 households, so λ = 1 and causality does not matter. At PV 1.5 every
household forfeits, so all PV 1.5 MPC results use same-year information.

**14. Confirmed.** g_ref = g(0.35) comes from C3b's test-period mean SoC. The effect is about 3 PLN/yr (D1 vs
D1h). Take it from the development period.

**15. A real limitation.** The "actual" PV is modelled from Open-Meteo hourly irradiance and held flat over four
quarter-hours. Quarter-hour variability is missing and forecast errors are model-against-model. State it in the
draft; no measured PV for the site was found.

**16. Minor.** Radiation is an average over the preceding hour and temperature an instantaneous value at the hour
label; shifting both by −1 h puts the end-of-hour temperature on the whole hour. The mean of the two adjacent
values is better. Effect under 0.3 % of PV.

**17 and 18. Two different questions.** 336–361 is the 95 % interval of the median over households (household
resampling, one year); 91–629 is the weekly block bootstrap (which weeks of prices and weather). The second is the
right one for "a future year" but mixes seasons and holds the ageing fixed; stratify the blocks by season and
report both, labelled.

**19. Confirmed.** Stage 2 (6396341), C3b (cf3108b) and C4 (41f971e) committed design and results together;
separate design commits start with H3 (bb862d9). Commit 258fe4f (12:11) cites the June 2026 midday RCE minimum,
which is test-period data, in a design review. The draft must say which designs were committed before their runs
and disclose this.

**20. Confirmed.** "Loses 86–362 PLN" holds under the headline Naumann model; under BLAST lab scalars C1 is +163.
Add "under the headline ageing model".

**21. Confirmed.** Median NPV (10 kWh, PV 1.0, median cost, no PME2): C1 G11 −22,831 over 15 years without
residual, −19,857 with; C3b-g G12 −15,306 and −13,982. Ten years: −18,922 / −18,307 and −15,665 / −14,520. The
sign holds.

**22. Confirmed.** The operator table's break-evens (720 and 1,030 with PME2) come from the H3 framework (cost
c·K, no fixed cost); "about 700" in the abstract comes from the cost framework (F = 2,000 + PME2). Label each.

**23. Confirmed.** The 2.2× rule is in PLAN but not enforced. Battery power at 0.5C exceeds 2.2 × PV power for
0/0/1/2/37 of 74 households at 2.5/5/7.5/10/20 kWh (PV 1.0) and 1 and 7 at 10 and 20 kWh (PV 1.5). Above the
ratio the power is summed for the connection, which needs new connection terms rather than being banned, so
either cap the power or flag those runs.

**24. Partly sourced now.** The 2.2× rule: the amendment of the RES act published as Dz.U. 2026 poz. 1347, in
force from 2026-12-01 ([elektromobilni](https://elektromobilni.pl/nowe-zasady-dla-fotowoltaiki-od-1-grudnia-magazyn-energii-moze-byc-ponad-dwa-razy-mocniejszy/),
[globenergia](https://globenergia.pl/nowe-zasady-przylaczania-magazynow-energii-juz-obowiazuja-co-zyskaja-prosumenci/)).
Grid charging: lawyers quoted by [gramwzielone](https://www.gramwzielone.pl/energia-sloneczna/20280501/czy-prosument-moze-przetrzymac-energie-aby-sprzedac-ja-po-wyzszej-cenie-rce)
and [globenergia](https://globenergia.pl/czy-prosument-moze-odsprzedawac-energie-z-magazynu-odpowiedz-zaskakuje/)
hold that grid energy in the battery is for own use only, which C3b-g (no battery export) respects; there is no
statute text or regulator ruling in the repo. Refund cap: art. 4 ust. 11a pkt 2 caps the refund at 30 % of the
value of energy fed in that month; whether that value includes the 1.23 factor is not settled in the sources
found, and the model takes the lower base. The PLAN "Open" list stays open on these two.

**25. Conditional.** RCE is set from TGE day-ahead prices
([gramwzielone](https://www.gramwzielone.pl/?p=20335133)) and household dynamic offers mostly settle on hourly
day-ahead prices ([globenergia](https://globenergia.pl/taryfa-dynamiczna-na-prad-jak-dziala-i-komu-moze-sie-oplacic/)),
so RCE is a fair proxy, but it was not checked against the ENTSO-E or TGE series and only one seller's adder was
used. Qualify the claim.

**26. Confirmed mismatch.** Bills use the hourly mean of quarter-hour RCE (`tariff_dynamic`); the MPC planner
gets the quarter-hour price through `DynamicImport`. C\* is consistent. The within-hour deviation is small: mean
|quarter-hour − hourly mean| 0.030 PLN/kWh (95th percentile 0.117) against a median daily range of 0.756. Plan on
hourly means.

**27. The code is right, PLAN is wrong, and a rule is missing.** The battery cap is 16,000 PLN for net-billing
prosumers ([globenergia](https://globenergia.pl/nowa-dotacja-do-magazynow-energii-ruszy-we-wrzesniu-do-wziecia-nawet-19-tys-zl/));
19,000 per metering point includes heat storage and a hybrid inverter. PME2 also requires at least 2 kWh of
capacity per kWp of PV ([gramwzielone](https://www.gramwzielone.pl/?p=20371306)), plus EMS, island operation and
at most 3,000 PLN/kWh. With the 2:1 rule, 10 kWh is ineligible for 26 of 74 households at PV 1.0 and 61 of 74 at
PV 1.5; 20 kWh for 0 and 7. Every PME2 result is overstated for those households.

**28. Yes, with a thin margin.** `previous_day1` drops the first 24 hours of each run
([Open-Meteo](https://openmeteo.substack.com/p/weather-forecasts-from-previous-model-runs)), so a value for time V
comes from a run started 24–30 h before V (6-hourly runs) and published 6–7 h after its start, i.e. available
17–24 h before V. The code uses day-1 values from 18 h before V, so in the worst case about an hour too early; it
depends on the model's run times. Add a sensitivity with
three more hours of lag, or use the Single Runs API.

**29. Probably the best-match model mixing, not a misreading.** best_match switches models by lead time; the
bias was not tested with a fixed model. Open.

**30. Yes for the job checked.** One H3 job (C1, h01, 16 rows) rerun with the current code matches its cache to
0.0 PLN. Other caches were not rerun; options added since default to the old behaviour.

**31. Confirmed.** highspy is not in `requirements-lock.txt`, CI runs the scipy path and skips the comparison
test. One household-year of C\*: 267.54 PLN with highspy and 267.42 with scipy (discharge within 0.2 kWh), i.e.
alternate optima. Lock highspy and run the test in CI.

**32. Confirmed and negligible.** The third steady-state year (2027-12 to 2028-11) is shifted by 730 days, so after
29 February 2028 each day lands one date early. Against a calendar-year shift: −5.9 to +0.1 PLN/yr (C1, 10 kWh).

**33. Bug, fixed.** The open balance was valued at 0.30 per PLN of deposit; the refund pays 0.30 of the export
value without the 1.23 factor, i.e. 0.30 / 1.23 = 0.24 per PLN. Only `demo` uses it; no published result changes.
