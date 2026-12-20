# Pacing-floor confirmation: results

Protocol `pacing_confirm_protocol.md` (frozen at ec7bfa3); runner `scripts/run_pacing_confirm.py` (smoke-tested on separate seeds 68100000-68100009).
Seeds 68000000-68000199, 200 retained streams in every cell, strengths 0.75 and 1.00, budgets 0.05 / 0.10 / 0.20. Tables:
`pacing_confirm_by_cell.csv`, `pacing_confirm_claims.csv`. Pre-onset alarms: 0 in every cell and rule.

## Pre-stated claims (all cells listed for a claim must meet the bound)

| Claim | Cells | Result | Confirmed |
|---|---|---|---|
| P1: fixed gating detects earlier than paced 0.10 (paired restricted-mean difference, lower bound > 0) | budgets 0.10, 0.20 x 2 strengths | differences +340/+221 (0.75) and +476/+241 (1.00) events; lower bounds 285, 204, 422, 223 | yes |
| P2: paced 0.10 processes more events than fixed | budget 0.05 x 2 strengths | +929 and +986 events; lower bounds 906, 965 | yes |
| P3a: floor 0.40 shortens restricted-mean time against 0.10 | budget 0.10 x 2 strengths | -119 and -252 events; lower bounds 98, 223 | yes |
| P3b: floor 0.40 still processes more events than fixed | budget 0.05 x 2 strengths | +158 and +133 events; lower bounds 145, 122 | yes, narrowly in substance (below) |

## What the claims leave out
- The P3b bound is met, but the horizon gain mostly disappears at budget 0.05. Paced 0.10 processes +929 events more than fixed (strength 0.75);
  paced 0.40 processes +158 more, so about 83% of the gain is gone. At the same budget the restricted mean time improves only slightly
  (0.75: 1537 to 1463; 1.00: 1477 to 1377), and detection probability at strength 1.00 is lower with the higher floor (0.24 to 0.19).
  A higher floor therefore helps delay at budget 0.10 (-9% and -22% in restricted mean time) but at budget 0.05 it
  gives up most of the horizon benefit for a small delay benefit. The plan's wording was "without materially reducing the horizon advantage"; that is not supported at 0.05.
- Budget 0.20: all three paced floors are identical (the floor never binds); the paced arms take about 1.4-1.7x longer than fixed
  (731 against 510 at strength 0.75; 604 against 363 at 1.00) for a full 2400-event horizon against about 2000 and 1800. Fixed spends 478 labels
  against 410 for paced.
- Detection probability is not improved by pacing at 0.05 (fixed 0.16 and 0.26; paced 0.10 0.13 and 0.24) and is 8 points higher at 0.10 for strength 0.75
  (0.64 against 0.56) and 2 points higher at strength 1.00 (0.76 against 0.74). That is not claimed as a pacing benefit.

## Survival-style summaries
- Restricted mean time to detection (undetected counted at the window) is the primary summary and the one the claims use.
- The Kaplan-Meier restricted mean (`rmst_km`) censors streams where the monitor stopped (reserve exhausted) without an alarm. It is lower than the
  primary summary for fixed gating at 0.05 and 0.10 (e.g. 954 against 1415; 649 against 936 at strength 0.75) because it
  assumes the stopped streams would have followed the alarm hazard of the remaining ones. That assumption is not justified, since stopping is
  caused by spending, so this is a sensitivity analysis and not an estimate. It does not reverse any ordering at 0.10 and 0.20; at 0.05 it makes
  fixed gating look much faster than the primary summary does, so the 0.05 comparison depends on how exhausted-reserve streams are treated.
- Delay given detection is longer for paced rules, in part because they keep monitoring after fixed gating has stopped.

## Reading rules applied
P1, P2, P3a, P3b are met as stated, so the 0.10-floor results are confirmed on fresh seeds and the higher floor is supported at budget 0.10.
At budget 0.05 the evidence says the higher floor is a bad trade, so 0.40 is not recommended there. Nothing here
shows pacing improving detection probability.
