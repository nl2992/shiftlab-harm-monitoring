# Non-inferiority confirmation: protocol (tracker 2 follow-up). Frozen BEFORE any run: 2026-12-19

Motivation: docs/kdd_delay2_results.md found V2 - de = -0.004 [-0.013, +0.004] on detection and a large benign-burst exhaustion reduction. The non-inferiority reading was post hoc. This run tests it with a pre-registered, deliberately modest margin (0.03, just outside the observed -0.004 [-0.013, +0.004]) on a fresh seed block. No arm or parameter is changed.

## Design
Arms: de (DE-CuSum-style, delay-unaware), v2, plus descriptive de_pa, v2_nopause, full_feedback. All on the SR engine, hard cap, drain=True, constant delay. Parameters identical to run_kdd_ablate.py.
Seeds: block 86,000,000 + 1000*cell + rep (fresh; never used). 400 reps/cell.
Panel A (family A, c=5): exactly the Phase 2 confirmatory CONF panel (harmful_burst, transient, benign_burst, stable_null).
Panel C (family C, conditional null holds, variable tariffs): harmful_burst x harm {moderate,strong} x onset {.25,.5,.75} x delay {0,25,100,200} x budget {10,20%}; benign_burst x onset x delay x budget {10,20%}; stable_null x delay x budget {10,20%}. Replication of generalisation; reported separately, gated only where stated.

## Hypotheses (margins fixed here)
Unit of analysis: paired differences by (cell, rep), 95% percentile bootstrap over reps (10,000 resamples, seed 1), pooled over onsets as stated.
H-N1 (primary, non-inferiority): harmful_burst, both harms, delays {25,100,200}, budgets {10,20%}, pooled over onsets, panel A: lower CI bound of detection(V2) - detection(de) > -0.03.
H-N2 (delay-free): same cells at delay 0: lower bound > -0.03.
H-N3 (budget preservation, non-inferiority only): benign_burst panel A, budget 10%, delays {25,100,200}, pooled over onsets: upper CI bound of exhaustion(V2) - exhaustion(de) < +0.03 (V2 is no worse than DE-CuSum). No superiority bar is set; the size of any reduction is reported descriptively, per delay.
H-N4 (validity): hard-budget violations exactly 0 for all capped arms; stable_null false-alarm Clopper-Pearson upper bound <= 5% per arm per panel.
H-N5 (replication): same as H-N1 and H-N3 on panel C. Failure is reported and limits the claim to family A.
Secondary (descriptive): per-delay and per-budget N1 differences; V2 - v2_nopause; V2 - de_pa.

## Decision
All of N1, N2, N3, N4 met: state "V2 is non-inferior to DE-CuSum on detection (margin 0.03) and no worse on benign-burst exhaustion (reduction reported descriptively)" as a confirmed result, on family A (and C if N5 met). N1 fails: keep the exhaustion-only claim and say detection non-inferiority is not established at 0.02. N3 fails: drop the budget-preservation claim. Nothing in this protocol is altered after the data are seen; deviations are logged in the results file.

Note (2026-12-19, before any run): an earlier draft of this file used margin 0.02 and a strict exhaustion < 0 bar; both were relaxed to the modest values above at the user's direction, before data collection. No superiority bar is set anywhere.
