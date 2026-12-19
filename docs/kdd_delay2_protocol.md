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
