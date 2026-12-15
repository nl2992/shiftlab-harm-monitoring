# Gas Sensor Array Drift: results

Protocol `gas_sensor_protocol.md` (frozen 6e1e740 before any run); runner `scripts/run_gas_sensor.py` (smoke-tested on separate seeds 69200000-). Alternative seeds 69000000-199,
null seeds 69100000-999. Tables: `gas_sensor_alt_summary.csv`, `gas_sensor_null_summary.csv`. Costs are imposed (FN 5, FP 1); the "harm" is the frozen batch-1-2 logistic model's
excess cost over a refit-per-batch reference on real labels. Six tasks share data and are not independent.

## Endpoints
| Endpoint | Result | Met |
|---|---|---|
| X1 calibration: upper 95% bound <= 0.05 in all 24 null cells | 0 of 1,000 false alarms in every cell; upper bound 0.37% | yes (but weakly informative: sign-flipped costs have mean 0, far below epsilon = 0.1, so alarms were almost impossible) |
| X3 no spurious alarms where full feedback is silent (tasks 2, 3, 4) | gated: 0 alarms in 600 streams; uniform: 1 of 200 (task 4, budget 0.20, at batch 10) | yes |
| X2 verdict agreement where full feedback alarms (tasks 1, 5, 6) | **fails in tasks 5 and 6** | **no** |

Full feedback alarms in tasks 1 (event 1,784, batch 6), 5 (7,718, batch 8) and 6 (5,488, batch 7), and not in 2, 3, 4.

## X2 detail (alarm probability, median first-alarm event; gated vs uniform)
- **Task 1:** passes at all budgets (alarm probability 1.0 in both; median 4455 vs 4461, 1798 vs 4207, 1786 vs 2575 at budgets 0.05/0.10/0.20). Gated is much earlier at 0.10 and 0.20.
- **Task 5:** fails at 0.05 (gated 0.000, uniform 0.065) and 0.10 (0.005 vs 0.165); passes at 0.20 (1.000 vs 0.375, median 7735 vs 7963).
- **Task 6:** fails at 0.05 (gated 0.095, uniform 1.000); at 0.10 and 0.20 both always alarm, but gated alarms later (median 6709 vs 5627; 5710 vs 5555), failing the median criterion.
- Labels: gated spends well below nominal (e.g. task 6, budget 0.20: 894 vs 2,386; task 3: 90 vs 591 at 0.05) and below uniform in every task.

## Reading
On a real drifting stream, disagreement gating is not reliably better than uniform labelling for detection. It never produced a spurious alarm and used 1.1 to 13.4 times fewer labels across the 36 task-budget cells (a lower bound
on what is saved is not claimed), but in two of three alarming tasks it missed or delayed the alarm that uniform sampling found at low budgets. Likely contributors (not tested here; do not retune): disagreement is concentrated in batches
7 and 10, the 200-event pacing/propensity window is seeded from batches 3-4 where there is almost no disagreement (task 6 has none before batch 7), and the support bound 5/q + epsilon is large at low q.
The prediction q/r does not apply, because the harm here is not a stable-rate mean shift. This is a negative/mixed result for the gated arm's detection claim and a positive one for label savings and calibration.
No claim of natural operational harm is made; a frozen-model drift cost under imposed costs is detected by full feedback in three of six tasks.

Note (2026-12-15): in the null script replicate s draws signs from default_rng(seed+1) and replicate s+1 draws coins from default_rng(seed+1), and the last replicate's sign seed is 69101000, outside the declared block. Adjacent replicates are therefore not fully independent; with 0 alarms in every cell the verdict is unchanged. A protocol deviation.
