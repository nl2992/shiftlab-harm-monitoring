# Paper 3 WP5 and WP6: descriptive runs after the WP4 NO-GO

Run 2026-12-13/14 at the user's request, with `--descriptive`. WP4 failed its gate
([phase report](phase_report.md)), so nothing here is confirmatory and nothing here reopens the
gate. No configuration met the freeze rule (charter A3.1); `raea_b40_k50`, the best WP4
configuration, stands in as the "frozen" arm. The confirmation blocks (`confirm`, `g2confirm`) and
the `null_rerun` block remain unopened.

## WP5 null calibration (block `null`, seeds 65,200,000-65,201,999)

Command: `run_pathwise_budget_grid.py --block null --stage null --frozen raea_b40_k50
--descriptive`, then `analyze_pathwise_null.py`. 2,000 streams per cell; 4 null cells (N1-N4,
boundary null) by 2 budgets (5%, 20%); 20 arms. Wall time 25 minutes on 9 workers.

**Every arm passes the A3.3 rule:** every Clopper-Pearson upper bound at level
`1 - 0.05/8` is at most 5%. The worst bound is 4.26% (`evidence_directed__plain`, N2 at 20%,
63 of 2,000). The binding cell is N2 (benign burst at the boundary null) at 20% for almost every
arm, as expected: the burst raises the labelled boundary-null events.

| Arm (plain / started) | N1 5% | N2 20% | N4 5% |
|---|---|---|---|
| fixed | 51 / 33 | 62 / 53 | 46 / 16 |
| paced | 59 / 35 | 55 / 53 | 46 / 16 |
| `raea_reserveonly` | 52 / 38 | 62 / 54 | 46 / 16 |
| `raea_b40_k50` | 21 / 6 | 62 / 55 | 11 / 3 |

False alarms out of 2,000. The growth-step RAEA arms alarm less often outside the burst
(N1, N3, N4) because they sample little at the base rate: the same behaviour that cost them
46 points of detection in S1 (WP4). The low false-alarm count is not extra calibration.
Full table: `outputs/pathwise_budget/null_null/null_calibration.csv`.

## WP6 EIA paired-reserve paths

**Data.** A fresh `EBA.zip` downloaded 2026-12-14 (711 MB, SHA-256 `074c0004...`, EIA
last-modified 2026-12-13). It is **not** the registered snapshot (`3a6143c4...`, 2026-10-20);
EIA republishes daily and may revise history. Streams were built with the registered windows
and code by `scripts/build_eia_paired_reserve_snapshot.py` into
`outputs/eia_paired_reserve_20261213/` (manifest records the hash and `is_registered_snapshot:
false`). Replay: `run_pathwise_budget_eia.py --frozen raea_b40_k50 --descriptive --streams-dir
outputs/eia_paired_reserve_20261213`, 200 query-coin replicates per path, budgets 5% and 20%,
unit tariffs, oracle excluded (no known onset).

| Path | Events | Disagreements | Mean paired cost on disagreement |
|---|---|---|---|
| CISO 2025 | 8,640 | 3 | -1.0 |
| CISO 2026 | 6,954 | 150 | +4.5 |
| ERCO 2025 | 8,664 | 1 | +5.0 |
| ERCO 2026 | 6,810 | 7 | +0.7 |

**Findings.**
1. **The budget never binds.** Disagreements are rare (0.01%-2.2% of hours), so a 5% budget
   (about $350-430 per path) exceeds the cost of labelling every disagreement. Fixed and
   exact-growth label all of them at both budgets. The allocation problem Paper 3 targets does
   not arise on these paths.
2. **CISO 2026 is the only path with an alarm.** Every started-engine incumbent and full
   feedback alarms on all 200 replicates at both budgets; every plain-engine arm never alarms
   (pre-onset drift of `-eps` per event over thousands of agreements buries the evidence, as in
   WP1).
3. **RAEA does not alarm on CISO 2026, with either engine.** It spends $8-13 of a budget above
   $300. The rehearsal year it is seeded from has 13 disagreements with mean paired cost -2.2,
   so predicted growth starts negative and the growth step keeps `q` near its floor. This matches
   the WP4 growth defect (S1); the q path was not recorded here, so the mechanism is inferred
   from spend, not traced.

Full table: `outputs/pathwise_budget/eia_descriptive/summary.csv`.

## Effect on the record

None on the verdict. WP5 shows the arms are valid at the registered null cells, which the
theory already guarantees; WP6 shows the budget is slack on the registered EIA paths and that
RAEA's growth step misses the one alarming path. Both support the NO-GO.
