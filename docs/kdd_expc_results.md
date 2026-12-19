# Exp C results: power under label delay and variable tariffs (protocol kdd_expc_protocol.md; seeds 75,000,000+; 200 reps/cell; family A, strong harm)

Descriptive, no gate. 24,000 arm-paths: 0 hard-budget violations; 2 false alarms in total. Binomial sd of a cell proportion at 200 reps is up to 0.035, so differences below about 0.07 are not distinguishable.
Raw: artifacts/kdd_raw/expc.csv.gz. Columns are arms; rows (tariffs, budget, delay in events).


## harmful_burst detection

|                        |   de_cusum@mix |   fixed_reserve@sr |   full_feedback@mix |   paced_gate@sr |   v2@sr |
|:-----------------------|---------------:|-------------------:|--------------------:|----------------:|--------:|
| ('unit', 0.05, 0)      |           0.26 |               0.1  |                0.57 |            0.01 |    0.01 |
| ('unit', 0.05, 5)      |           0.07 |               0.07 |                0.51 |            0.02 |    0.12 |
| ('unit', 0.05, 25)     |           0.03 |               0.04 |                0.58 |            0.01 |    0.04 |
| ('unit', 0.05, 100)    |           0    |               0.06 |                0.47 |            0    |    0.09 |
| ('unit', 0.1, 0)       |           0.46 |               0.3  |                0.47 |            0.11 |    0.28 |
| ('unit', 0.1, 5)       |           0.34 |               0.31 |                0.48 |            0.15 |    0.52 |
| ('unit', 0.1, 25)      |           0.16 |               0.44 |                0.58 |            0.18 |    0.42 |
| ('unit', 0.1, 100)     |           0.14 |               0.39 |                0.44 |            0.14 |    0.42 |
| ('variable', 0.05, 0)  |           0.24 |               0.04 |                0.48 |            0    |    0.02 |
| ('variable', 0.05, 25) |           0.02 |               0.08 |                0.5  |            0    |    0.04 |
| ('variable', 0.1, 0)   |           0.5  |               0.36 |                0.52 |            0.16 |    0.32 |
| ('variable', 0.1, 25)  |           0.18 |               0.44 |                0.55 |            0.16 |    0.45 |

## silent_deterioration detection

|                        |   de_cusum@mix |   fixed_reserve@sr |   full_feedback@mix |   paced_gate@sr |   v2@sr |
|:-----------------------|---------------:|-------------------:|--------------------:|----------------:|--------:|
| ('unit', 0.05, 0)      |           0.64 |                  1 |                0.88 |            0.99 |    0.8  |
| ('unit', 0.05, 5)      |           0.61 |                  1 |                0.86 |            0.99 |    0.89 |
| ('unit', 0.05, 25)     |           0.62 |                  1 |                0.86 |            0.98 |    0.94 |
| ('unit', 0.05, 100)    |           0.44 |                  1 |                0.77 |            0.94 |    0.83 |
| ('unit', 0.1, 0)       |           0.69 |                  1 |                0.86 |            1    |    0.78 |
| ('unit', 0.1, 5)       |           0.7  |                  1 |                0.89 |            1    |    0.88 |
| ('unit', 0.1, 25)      |           0.65 |                  1 |                0.82 |            1    |    0.93 |
| ('unit', 0.1, 100)     |           0.52 |                  1 |                0.72 |            1    |    0.76 |
| ('variable', 0.05, 0)  |           0.6  |                  1 |                0.82 |            0.98 |    0.81 |
| ('variable', 0.05, 25) |           0.56 |                  1 |                0.85 |            0.96 |    0.94 |
| ('variable', 0.1, 0)   |           0.64 |                  1 |                0.86 |            1    |    0.78 |
| ('variable', 0.1, 25)  |           0.58 |                  1 |                0.85 |            1    |    0.95 |

## Reading (exploratory; post-hoc observations, not pre-registered hypotheses)
- Full feedback is flat in delay (0.44-0.58): delay alone costs an uncapped monitor little at this horizon.
- The pausing baseline loses power with delay in harmful bursts: de_cusum@mix at 10% budget 0.46 / 0.34 / 0.16 / 0.14 at delay 0 / 5 / 25 / 100; at 5% budget 0.26 -> 0.00. Its ON/OFF switching reacts to evidence that is already stale.
- V2 does not show that loss at 10% budget (0.28 / 0.52 / 0.42 / 0.42) and exceeds de_cusum@mix at delay >= 5 there (0.52 vs 0.34, 0.42 vs 0.16, 0.42 vs 0.14); at 5% budget all capped arms are at 0.00-0.12. At delay 0 the confirmatory ordering (de_cusum above V2) is reproduced (0.46 vs 0.28). The delay >= 5 comparison is not a confirmed result: it is post-hoc, one family, one scenario, one seed block, and no multiple-comparison control.
- Silent deterioration: SR-engine gating (paced, calendar reserve) stays at 0.94-1.00 for every delay; de_cusum@mix falls from 0.64-0.69 to 0.44-0.52 at delay 100; V2 stays 0.76-0.95.
- Variable tariffs change little.
- Not done (recorded reason): noisy rho estimate, informative/uninformative proxies, multiple interventions need new generators that were not built under the diagnostic pivot (R5).
