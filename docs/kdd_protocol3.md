# Protocol 3: multi-episode downstream detection (tracker 3, T03/T07-T10). Frozen BEFORE any multi-episode run: 2026-12-20

Question: does preserving budget through benign disagreement episodes improve detection of a LATER genuine regression? V2 and DE-CuSum (delay-unaware) are compared engine-matched; no arm or parameter changes from run_kdd_ablate.py. A failed hypothesis is reported as failed and never redefined.

## Scenarios (burst.py; all with hard budget, SR engine, drain=True, constant delay, ONE alarm, run stops at first alarm)
- benign_then_harm: benign disagreement burst [0.2n, onset), then harmful burst from onset (existing; used in earlier development runs docs/kdd_expc2_results.md, so these are development data).
- repeated_benign_then_harm (NEW): three 200-event benign bursts at 0.10n, 0.25n, 0.40n (clipped at onset), then a persistent harmful burst.
- benign_then_silent (NEW): benign burst [0.2n, onset), then excess harm with the disagreement rate back at baseline (silent deterioration after a benign change).
- harm_recover_harm (existing): harmful burst of 400 events, recovery of 400, second harmful burst. Used ONLY for first-episode detection (H-M2).
Onset fractions: 0.5 and 0.75 (0.25 and 0.5 for harm_recover_harm). Harm: strong and moderate (strong only for harm_recover_harm). Delays {0,25,100,200}. Budgets {10%, 20%}. Families A (400 reps/cell) and C (200 reps/cell; conditional null holds).
Pre-onset interval is a null interval (excess 0.05 < eps = 0.1): an alarm before onset is a false alarm.

## Arms
Primary comparison: v2 vs de. Descriptive: de_pa, v2_nopause, fixed_reserve (calendar), paced_gate, full_feedback (uncapped, excluded from budget metrics).

## Seeds
Development smoke (no gates, no tuning): 87,000,000 + 1000*cell + rep, 40 reps, family A. Confirmatory: 88,000,000 + 1000*cell + rep (fresh), cell index = position in cells("A") + cells("C") in scripts/run_kdd_multiep.py.

## Metrics (per path)
detected = alarm at or after onset; pre_alarm (false alarm); rem_at_onset = 1 - spent/budget at onset (NaN if pre_alarm); exh_pre_onset; loss = number of harmful-support events (excess > eps) from onset until alarm or horizon end; rec300/rec600 = detected within 300/600 events of onset; ep1/ep2 for harm_recover_harm (alarm in the first harmful window / after the second began).

## Hypotheses (modest, margins fixed here). Unit: paired differences by (cell, rep); 95% percentile bootstrap, 10,000 resamples, seed 1.
H-M1 (primary, downstream detection): family A, scenarios benign_then_harm, repeated_benign_then_harm, benign_then_silent (pooled), strong harm, delays {25,100,200}, budgets {10,20%}, pooled over onsets: detection(V2) - detection(de) has 95% CI lower bound > 0. The size is reported against the roadmap target of +5 pp but the pass bar is only lower bound > 0.
H-M2 (first episode not harmed): harm_recover_harm, family A, delays {25,100,200}: ep1(V2) - ep1(de) lower bound > -0.03.
H-M3 (replication): family C, same cells as H-M1: point estimate > 0 and lower bound > 0. If not met, the claim is limited to family A.
H-M4 (validity): hard-budget violations exactly 0 for all capped arms; pre-onset (null interval) false-alarm Clopper-Pearson upper bound <= 5% per arm per family.
H-M5 (mechanism, descriptive plus one gate): rem_at_onset(V2) - rem_at_onset(de) > 0 with CI lower bound > 0, same cells as H-M1. If H-M1 passes but H-M5 does not, the budget-preservation explanation is NOT supported and the paper says so.
Secondary, descriptive only: loss, rec300, rec600, monitoring survival (1 - exh_pre_onset), per-scenario, per-delay, per-budget, delay 0, moderate harm, V2 - v2_nopause, V2 - de_pa, V2 - fixed_reserve.

## Decision (from the roadmap tree, no new gates)
H-M1 and H-M5 pass: report downstream detection benefit as a confirmed result (A, plus C if H-M3). H-M1 fails: report no downstream benefit; resource-efficiency framing only (loss, survival described). H-M1 passes but a scenario's pooled effect is negative: report per-scenario; claim only where positive. Deviations are logged in the results file with reasons.
