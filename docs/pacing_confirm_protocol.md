# Pacing-floor confirmation: protocol

Frozen before any run on the seeds below. Confirms `pacing_floor_followup_*` (exploratory, seeds 62000000-62000099) on fresh seeds
and adds survival-style summaries. Harness: `scripts/run_pacing_confirm.py`, which reuses the follow-up's `one_task` unchanged
(registered `harmful_adaptation` scenario, registered fixed08 engine, `comparison_seed`).

**Design.** Strengths 0.75 and 1.00, budgets 0.05, 0.10, 0.20, rules `fixed` (fixed gating), `paced_0.10` (registered), `paced_0.25`,
`paced_0.40`, all on the same streams and query coins. **Seeds 68000000-68000199** (200 per cell, never used). Streams without a
defined onset are dropped by the harness and the retained count is reported per cell.

**Summaries per cell and rule.** (1) detection probability by the common horizon (the post-onset window, `2400 - onset`);
(2) restricted mean time to detection up to that window, undetected counted at the window (same as the earlier `censored_delay`);
(3) Kaplan-Meier restricted mean with censoring at the monitor's stopping time when it stopped without alarm (reserve exhausted),
reported as a sensitivity because that censoring is not independent of the stream; (4) delay given detection, secondary; (5) events
processed (horizon) and labels spent; (6) pre-onset alarms.

**Paired comparisons** are within seed, bootstrap 10,000 resamples, seed 20261215; "lower bound" is the 5th percentile of the mean difference.

**Pre-stated claims (cells: both strengths).**
- **P1, fixed gating detects earliest where budget covers disagreement:** `restricted_mean(paced_0.10) - restricted_mean(fixed)` has a lower bound
  above 0 at budgets 0.10 and 0.20 in both strengths (4 cells).
- **P2, pacing extends the horizon:** `horizon(paced_0.10) - horizon(fixed)` has a lower bound above 0 at budget 0.05 in both strengths (2 cells).
- **P3, a higher floor helps delay without losing the horizon gain:** `restricted_mean(paced_0.10) - restricted_mean(paced_0.40)` has a lower
  bound above 0 at budget 0.10 in both strengths (2 cells), and `horizon(paced_0.40) - horizon(fixed)` has a lower bound above 0 at budget 0.05 in both strengths (2 cells).
- A claim counts as confirmed only if every cell listed for it meets the bound. Otherwise it stays exploratory and is reported with the cells that failed.

**Reading rules.** If P3 fails, the original 0.10-floor results remain exploratory and 0.40 is not presented as a recommendation. If P1 fails,
the "pacing costs detection speed" statement is withdrawn for the failing budgets. All floors and cells are reported whatever happens.
Detection probability is not claimed to improve with pacing; that is a stated non-claim from the earlier follow-up.
