# C3 null calibration results (protocol kdd_calibration_protocol.md; seeds 72100000 + 40000*config + path; 5000 paths per arm-config)

Per arm-config table: `kdd_calibration_summary.csv`. 35 arm-configs, 175,000 full-horizon (n = 2400) paths, family A, ever-alarm with the monitor stopped at the first alarm, one-sided Clopper-Pearson upper bounds at simultaneous confidence 1 - 0.05/35.

| result | value |
|---|---|
| arm-configs with simultaneous upper bound <= 0.05 | 35 of 35 |
| largest observed ever-alarm rate | 0.0198 (de_cusum@mix, variable tariffs, boundary burst r = 0.2) |
| largest simultaneous upper bound | 0.0264 (same cell) |
| frozen candidate V2: largest rate / bound | 0.0156 / 0.0216 (delay 25, boundary burst) |
| hard-budget violations (spent > budget) | 0 in all 175,000 paths |
| delays 25 and 100, variable tariffs U[0.5, 2.5] | all pass (max bound 0.0264) |
| interior nulls (stable, benign burst) | 0-6 alarms in 5000 paths per arm |

Reading. At the least favourable null (excess exactly eps), none of the five arms exceeds its nominal level; empirical rates sit at 0.2-2.0% against alpha = 5% (the anytime-valid price plus a conservative mixture), consistent with Theorem 1 and with the stake-limited growth of these engines. Fixed label delays and variable tariffs keep calibration, as the delayed-reveal remark in T1 predicts. This calibration covers family A only: the conditional-null assumption fails for clustered arrivals (family B), where the same arms showed ever-alarm rates up to 4.35% at horizon 600 (docs/kdd_validity_check_results.md). Precision: with 0 alarms in 5000 paths the simultaneous upper bound is 0.0013; the largest bound (0.0264) is well below 0.05, so the pass is not an artefact of low power. Not covered: random (outcome-dependent) delays, missing-not-at-random labels, other horizons.
Leakage and independence audit: docs/kdd_leakage_audit.md (oracle-field scan, current-event flip test for all 10 capped arms, 10 disjoint seed blocks).
