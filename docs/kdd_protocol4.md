# Protocol 4: fresh-seed confirmation of horizon-paced pausing (hpp). Frozen BEFORE any run: 2026-12-20

Background: the held-out frontier (docs/kdd_baselines_results.md) shows that DE-CuSum pausing plus horizon pacing (de_linpace) matches or exceeds V2 and that V2's burst trigger and multipliers add nothing. Horizon-paced pausing (hpp) is that algorithm at its dev best-J configuration (h 0.03, b 0.002, on_boost 1.0), selected on development seeds before any held-out data were generated. This protocol confirms it on fresh seeds against the delay-unaware DE-CuSum used in all earlier confirmations (de: h 0.05, b 0.002, on_boost 1.5), the dev-tuned DE-CuSum (de_tuned: h 0.05, b 0.001, on_boost 1.5, dev best-J), V2 (same parameters as before) and the calendar reserve (descriptive).

## Design
SR engine, hard cap, drain=True, constant delays {0, 25, 100, 200}, budgets {10, 20%}, strong harm, families A (200 reps/cell) and C (100 reps/cell), seeds 89,400,000 + 1000*cell + rep (cell = position in cells("A") + cells("C") of scripts/run_kdd_hpp.py; 240 cells).
Scenarios: benign_then_harm, repeated_benign_then_harm, benign_then_silent and harm_recover_harm (onsets 0.5/0.75; 0.25/0.5 for harm_recover_harm); single-episode harmful_burst and benign_burst (onsets 0.25/0.5/0.75); stable_null.

## Hypotheses (margin 0.03; paired percentile bootstrap over replicates, 95%, 10,000 resamples, seed 1)
H-S1 (downstream detection): late-episode detection hpp - de, three late scenarios pooled, delays 25/100/200, budgets 10/20%, onsets pooled: lower bound > 0, on family A and on family C.
H-S2 (single-episode non-inferiority): detection hpp - de, harmful_burst, delays 25/100/200, budgets 10/20%: lower bound > -0.03 on A and on C.
H-S3 (budget preservation, non-inferiority): benign_burst exhaustion hpp - de, 10% budget, delays 25-200: upper bound < +0.03 on A and on C.
H-S4 (first episode): harm_recover_harm first-episode detection hpp - de, delays 25/100/200: lower bound > -0.03 (family A).
H-S5 (against V2 and tuned DE-CuSum): late detection hpp - v2 lower bound > -0.03 and benign exhaustion hpp - v2 upper bound < +0.03 (hpp is non-inferior to V2); late detection hpp - de_tuned lower bound > 0.
H-S6 (validity): budget violations exactly 0; pre-onset false alarms (late scenarios) and stable_null alarms with Clopper-Pearson upper bound <= 5% per arm.
Descriptive: remaining budget at onset, mean detection time (censored lag) and deadline detection for hpp - de (latency reported with the other results), per-delay/budget/scenario, hpp - fixed_reserve.

## Decision
All of H-S1 to H-S4 and H-S6 met on family A: horizon-paced pausing is the paper's algorithm, V2 is reported as an equivalent variant. H-S5 met: the simplification costs nothing against V2. A hypothesis not met is reported as measured and the corresponding claim is narrowed. No margin or rule is altered after the data are seen.
