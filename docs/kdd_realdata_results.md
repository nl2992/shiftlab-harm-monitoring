# C5 real-data results (protocol kdd_realdata_protocol.md; seeds 74000000+1000*task+rep)

Per-cell numbers: `kdd_realdata_summary.csv` (6 arms x 3 budgets x tasks; Gas 100 reps/cell, UNSW 30, Gas null 50). Hard-budget violations: 0 in all 18911 rows.
Full-feedback verdicts (mix engine, eps = 0.1) reproduce the earlier registered ones exactly: Gas tasks 1, 5, 6 alarm at events 1784, 7718, 5488; tasks 2, 3, 4 and all five UNSW tasks do not alarm.

## Gas Sensor, tasks where full feedback alarms (alarm probability / median first-alarm event / mean labels, at budget 0.05 / 0.10 / 0.20)
| task | arm | alarm prob | median alarm event | mean labels |
|---|---|---|---|---|
| 1 | v2@sr | 1.00 / 1.00 / 1.00 | 1562 / 1557 / 1557 | 36 / 36 / 36 |
| 1 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 1503 / 1503 / 1503 | 21 / 21 / 21 |
| 1 | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 1785 / 1785 / 1785 | 36 / 36 / 36 |
| 1 | paced_gate@sr | 1.00 / 1.00 / 1.00 | 1789 / 1779 / 1566 | 45 / 50 / 48 |
| 1 | paced_gate@mix | 1.00 / 1.00 / 1.00 | 4423 / 1798 / 1786 | 122 / 68 / 70 |
| 1 | uniform_ht@mix | 1.00 / 1.00 / 1.00 | 4448 / 4208 / 1814 | 233 / 382 / 541 |
| 5 | v2@sr | 0.99 / 1.00 / 1.00 | 6437 / 6448 / 6437 | 56 / 58 / 59 |
| 5 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 6350 / 6350 / 6350 | 15 / 15 / 15 |
| 5 | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 6445 / 6445 / 6445 | 80 / 80 / 80 |
| 5 | paced_gate@sr | 1.00 / 1.00 / 1.00 | 3514 / 3387 / 3387 | 87 / 68 / 72 |
| 5 | paced_gate@mix | 0.00 / 0.00 / 1.00 | - / - / 7736 | 284 / 386 / 263 |
| 5 | uniform_ht@mix | 0.04 / 0.19 / 0.45 | 9059 / 7851 / 7740 | 585 / 1131 / 2105 |
| 6 | v2@sr | 1.00 / 1.00 / 1.00 | 5300 / 5297 / 5297 | 25 / 25 / 25 |
| 6 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 5271 / 5271 / 5271 | 11 / 11 / 11 |
| 6 | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 5320 / 5320 / 5320 | 23 / 23 / 23 |
| 6 | paced_gate@sr | 1.00 / 1.00 / 1.00 | 5316 / 5285 / 5283 | 26 / 26 / 26 |
| 6 | paced_gate@mix | 0.13 / 1.00 / 1.00 | 11593 / 6720 / 5707 | 316 / 163 / 142 |
| 6 | uniform_ht@mix | 1.00 / 1.00 / 1.00 | 5740 / 5626 / 5552 | 305 / 564 / 1111 |

- Every arm that uses the SR engine or pausing alarms in all replicates of tasks 1, 5, 6 at every budget with 11-90 labels (often 10-100x fewer than uniform HT at the same budget); the original registered paced gating with the mix engine (`paced_gate@mix`) misses tasks 5 and 6 at low budgets (task 5: 0.00 at 0.05 and 0.10), reproducing the earlier X2 failure, and uniform HT does so as well (task 5: 0.04 / 0.19 / 0.45). So the engine/pausing upgrades repair the earlier real-data detection failure; this is the first place where the new arms visibly beat the old ones, and it is a comparison against our own earlier method, not a new baseline win.
- Gas null (sign-flipped real costs, 900 streams per arm): 0 alarms in every arm, simultaneous-free CP upper bound 7.1% per arm-budget cell (only 150 replicates per cell; imprecise, so this is not a calibration claim; the synthetic calibration of C3 is the calibration evidence).

## The "silent" tasks (2, 3, 4): not a clean pass
Under the earlier X3 criterion (no alarm where full feedback is silent) four arms FAIL on task 4 (alarms out of 300 stream-budget replicates): de_cusum@mix 300, fixed_reserve@sr 300, v2@sr 299, paced_gate@sr 298; on task 2 paced_gate@sr alarms in 255 and fixed_reserve@sr in 21 of 300 (v2@sr and de_cusum@mix 0). paced_gate@mix and uniform_ht@mix never alarm on tasks 2-4. This is not evidence of invalid calibration: the SR-engine full feedback also alarms on task 4 (event 7320) and on task 2 (event 3071), task 4's overall paired cost (0.1065) exceeds eps = 0.1, and the equal-weight-mixture full-feedback reference used in X3 is diluted by the -eps drag on every event so it cannot see excess concentrated in a late batch. The reference verdict therefore depends on the engine; we do not know the true local excess and report both facts without declaring the alarms right or wrong. Task 3 (mean cost -0.025): no arm alarms.

## UNSW-NB15 (30 reps per cell)
No arm alarms in any of 5 tasks x 3 budgets (450 streams per arm); full feedback never alarms. Mean labels per stream: v2@sr 14, de_cusum@mix 6, fixed_reserve 128, paced 142, uniform HT 2688. Label-cheap and silent; says nothing about detection (nothing to detect), as before.

## What this does and does not establish for C5
Two real-data families were evaluated with the frozen panel (Gas Sensor: informative on 3 of 6 tasks; UNSW-NB15: vacuous for detection); EIA was blocked (C4). Tasks inside a family share data. The roadmap's target of at least three independent application families with natural deterioration and 12+ model-policy pairs is NOT met, and no claim is made that the KDD arms generalise across domains.
