# Gas Sensor Array Drift: external-domain protocol

Frozen before any monitor is run on the streams. Seen beforehand: outcome-free facts only (event counts and per-batch disagreement counts,
`gas_sensor_facts.json`); the builder also writes the paired costs but nothing derived from them was read. Provenance: `external_datasets_provenance.md`.

## Decision tasks
Six one-versus-rest tasks, target gas g in 1..6, all reported (no task chosen after the fact). Decision: raise an alarm if P(gas = g) >= 1/6 (cost-optimal for FN 5, FP 1). Imposed costs:
missed target 5, false alarm 1, otherwise 0. Costs are imposed research costs, not sensor-operation costs.
- **Deployed:** standardised logistic regression (C = 1, 2,000 iterations) fit once on batches 1-2 (1,689 rows) and frozen.
- **Reference:** the same model refit at the start of each batch b >= 3 on all labelled rows of batches < b (a batch-level label delay).
- **Paired cost:** `Z = c(deployed) - c(reference)`, in [-5, 5], exactly zero when the actions agree. One realised label scores both policies.
- **Stream:** batches 3-10 in file order, 12,221 events. File order within a batch is an assumption (no per-row timestamps).
- **Outcome-free facts:** disagreements per task 1990 / 859 / 185 / 1352 / 498 / 1467 (rates 0.163 / 0.070 / 0.015 / 0.111 / 0.041 / 0.120); in all tasks nearly all
  occur in batches 7 and 10 (and 6, 9 for some); none in batch 3 for any task. Disagreement is non-stationary.

## Monitors (frozen code, unchanged)
`replay_gated` with epsilon 0.1, alpha 0.05, constant tariff 1 per label. The first 200 stream events are a warm-up: they only seed the pacing window with observed disagreement
(no labels, no evidence), and monitoring starts at event 201. Arms: `gated_ht_paced`, `uniform_ht` (every event queryable, fixed rate r), and full feedback (the uniform arm at r = 1).
Budgets r in {0.05, 0.10, 0.20}.

## Runs and seeds (new)
- **Alternative (the real stream):** 200 query-coin replicates per task x budget x arm, coin seeds **69000000-69000199** (`default_rng(seed)`; one coin vector reused across arms).
- **Null (random orientation):** the same streams with each paired cost multiplied by an independent fair sign, 1,000 replicates per task, budgets 0.05 and 0.20, both arms, sign and coin seeds **69100000-69100999**.
  Costs keep their disagreement structure and have mean zero, so the null `E[Z] <= epsilon` holds.

## Endpoints (stated before running)
- **X1 calibration:** upper 95% Clopper-Pearson bound on the false-alarm rate at most 0.05 in each of 6 tasks x 2 budgets x 2 arms = 24 null cells.
- **X2 verdict agreement (tasks where full feedback alarms):** at each budget, alarm probability of the gated arm is at least that of the uniform arm minus 0.05, and its median first-alarm event is not later than the uniform arm's.
- **X3 no spurious alarms (tasks where full feedback does not alarm):** alarm probability at most 0.05 for both arms (the 200-replicate upper Clopper-Pearson bound is reported as well).
- **Descriptive:** alarm probability, median alarm event and batch, labels spent against nominal, for every task, budget and arm.

## Reading rules
- X1 failing: stop, investigate propensities and filtration before reading X2/X3.
- X2 failing in some task: report the task, budget, and the batch distribution of its disagreements; do not retune.
- If full feedback alarms in no task: the dataset gives no positive case; report that and keep X1/X3 as calibration evidence only.
- No claim about naturally occurring operational harm beyond "the frozen model's imposed-cost excess over a delayed-refit reference, on real sensor labels".

## Limits stated in advance
One dataset; six tasks share features and batches and are not independent; costs imposed; file order assumed; the reference is a retraining policy, not a ground-truth oracle; logistic regression only.
