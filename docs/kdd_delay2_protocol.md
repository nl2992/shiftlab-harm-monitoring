# Delay mechanism ablation: protocol (tracker 2, Phase 2). Frozen BEFORE any ablation run: 2026-12-19

Question: what produces V2's engine-matched advantage under delayed feedback (+0.082 CI [0.040,0.123] vs de_cusum@sr in docs/kdd_delay_results.md)? Disagreement-burst trigger, evidence-driven pausing, or neither (i.e. SR engine/pacing)?

## Arms (all on the SR started-mixture engine; hard cap on every capped arm)
| name | disagreement trigger | evidence pausing | pending-aware |
|---|---|---|---|
| de | no | yes | no |
| de_pa | no | yes | yes |
| v2 | yes | yes | no |
| v2_noburst (kappa=1e9) | no | yes | no |
| v2_nopause (pause=False) | yes | no | no |
| v2_pa | yes | yes | yes |
References: fixed_reserve (calendar), paced_gate, uniform_ht, full_feedback (uncapped). Pending-aware rule: a switch to OFF is deferred while any purchased label is unrevealed (S clamped at 0 when pending > 0); pending is past-measurable so Theorem 1 is unaffected.
Delay-adapted DE-CuSum = de_pa (the mandatory comparator). Secondary factorial on the mix and GRAPA engines is exploratory, run after the primary.

## Conventions
Primary uses drain=True (purchased labels are released after budget exhaustion) iff the P0.4 sensitivity run shows the choice changes any arm's detection by more than 2pp; otherwise drain=True anyway and both are reported. Declared max tariff from the stream (P0.5). Delay mechanism: constant here (random delays are Phase 4).

## Stages and seeds
1. Screen (development, exploratory): seeds 82,000,000+, 100 reps/cell, family A, 5 scenarios (harmful_burst, benign_burst, transient_harmful_burst, recurring_bursts, gradual_deterioration) x harm {moderate, strong} x delay {0,25,100,200} x budget {5,10,20%}. Used to choose the representative confirmatory panel; no gates.
2. Confirmatory panel (frozen after the screen, before it is run; added to this file as an addendum with its own seed block 83,000,000+): 500 reps per cell, onset {25,50,75%} added for the chosen scenarios.

## Primary hypotheses (modest gates, tracker 2)
H-A: V2 minus de_pa (delay-adapted DE-CuSum), paired detection difference, harmful burst, strong harm, delay in {25,100,200}, budgets {10,20%}: point estimate > 0 and paired bootstrap 95% CI lower bound > 0.
H-B (delay-free, delay 0, same cells): V2 - de_pa >= -0.05.
H-C (benign-burst exhaustion, delays 25/100/200): exhaustion(V2) - exhaustion(de_pa) <= +0.10.
H-D (validity): hard-budget violations exactly 0 over all capped arms; false alarms on stable_null cells CP upper bound <= 5%.
Mechanism reading (descriptive, not gated): the drop v2 - v2_noburst attributes advantage to the trigger; v2 - v2_nopause to pausing; v2_pa - v2 and de_pa - de to pending-awareness.
Decision tree (tracker): H-A met -> mechanism+method contribution; H-A not met but V2 > de (delay-unaware) -> mechanism/theory framing; otherwise kill superiority claim.
Metrics: detection, censored lag (n - onset when undetected), actual spend fraction, pending at stop, benign exhaustion, detection-vs-coverage Pareto.

## ADDENDUM 1 (2026-12-19, after the screen, before the confirmatory run): comparators, panel, seeds
Screen finding: de_pa is a degenerate (never-pause) comparator (docs/kdd_delay2_screen_results.md). To avoid a strawman win, H-A is evaluated against EACH of de and de_pa and a claim is made only where V2 is better than both; the delay-adapted comparator slot is honestly reported as "de_pa (degenerate) + de (delay-unaware)" and no better delay-adapted design is claimed.
H-A (restated): per cell group, V2 - de and V2 - de_pa paired detection differences with 95% bootstrap CIs; the pass condition is lower bound > 0 against both, harmful_burst, strong harm, delay in {25,100,200}, budgets {10,20%}, pooled over onsets.
H-C (restated, the likely real effect): benign-burst exhaustion difference V2 - de, pooled over delays 25/100/200 at 10% (hypothesis: negative, CI upper bound < 0).
H-E (mechanism): v2_noburst - v2 detection and exhaustion differences, equivalence margin +-0.05 (hypothesis: the burst trigger is inert, expected from the screen).
H-B, H-D unchanged. If H-A fails and H-C holds: report V2 as a budget-preservation mechanism, not a detection method.
Confirmatory panel (family A, SR engine, drain=True, 400 reps/cell, seeds 83,000,000 + 1000*cell + rep):
 - harmful_burst x harm {moderate,strong} x onset {0.25,0.5,0.75} x delay {0,25,100,200} x budget {10%,20%}  (48 cells; 5% omitted: no capped arm exceeds .11 in the screen, reported there)
 - transient_harmful_burst x strong x onset 0.5 x delay x budget {10%,20%} (8 cells)
 - benign_burst x onset {0.25,0.5,0.75} x delay x budget {5%,10%,20%} (36 cells)
 - stable_null x delay x budget {5%,10%,20%} (12 cells) for false alarms (CP upper bound).
Arms: de, de_pa, v2, v2_noburst, v2_nopause, v2_pa, fixed_reserve, paced_gate, full_feedback.
