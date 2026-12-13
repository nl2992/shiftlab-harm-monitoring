# WP1 results: the exhaustion-versus-dilution failure reproduces

Run: `scripts/run_pathwise_budget_grid.py --block dev --stage wp1` (seeds 65,100,000-65,100,099,
G1, all incumbents with both engines, 7 scenarios, 4 budgets), analysed by
`scripts/analyze_pathwise_budget.py`. The `exact_growth` rows used the pre-A1 alternative
(mean 1.0) and are superseded by the WP4 run. Maximum false-alarm rate in any cell: 0.01.

## Detection, S3 (benign burst from 1600, harm from 2400)

| Budget | fixed | paced | evidence-directed | exact-growth | DE on-off | oracle | full feedback |
|---|---|---|---|---|---|---|---|
| 2% | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.62 | 0.99 |
| 5% | 0.00 | 0.08 | 0.07 | 0.06 | 0.07 | 0.97 | 0.99 |
| 10% | 0.00 | 0.47 | 0.43 | 0.07 | 0.41 | 1.00 | 0.99 |
| 20% | 0.84 | 0.93 | 0.96 | 0.84 | 0.99 | 1.00 | 0.99 |

Incumbents are shown with the started engine (the plain engine detects at most 0.01 in S3
below 20%, because 2,400 pre-onset events bury the evidence). Full feedback spends about 816
dollars against a 160-dollar budget at 5%.

At 5%: fixed exhausts the budget before onset on 100% of streams (horizon monitored 0.60).
Paced survives (0.89 of the horizon) but runs at `q = 0.12` after onset. Evidence-directed,
exact-growth and DE on-off sit between the two (18-31% exhausted before onset, post-onset
`q` 0.28-0.37).

## Gate (charter Section 8, WP1)

| Condition | Result |
|---|---|
| Fixed at least as good as paced in S5 (registered ordering) | **Holds with the plain (registered) engine**: 0.01/0.02/0.13/1.00 against 0.00/0.00/0.13/0.88. **Reverses with the started engine**: 0.06/0.39/0.91/1.00 against 0.08/0.49/0.96/1.00 |
| Fixed exhausts before onset in S3 at `b <= 0.05` | Holds: 100% of streams at 2% and 5% (also 10%) |
| Oracle beats the best incumbent by at least 10 points in S3 at some budget | Holds: 0.97 against 0.08 at 5% (89 points); 0.62 against 0.01 at 2% |

**WP1 passes.** The allocation problem is real and large in S3. In S1, S2, S6 and S7 every
arm, including the oracle (at most 0.16 in S2/S6/S7), is near the floor at harm mean 2.0; those
cells can show degradation only.

Paper 1's saved runs (`outputs/gated_monitor_compare_rerun`) give the registered ordering
under harmful adaptation on its own generator: fixed 0.02/0.24/0.79/1.00 against paced
0.00/0.20/0.80/1.00 (100 streams per cell).

## WP4 analytic pre-screen (charter A2)

`scripts/run_pathwise_budget_prescreen.py`, S3, `b = 0.05`, mean-field, `eta = 0.2`.

| Rule | Predicted post-onset log-growth | Pre-onset spend (of 160) | Post-onset `q` | Post-onset events with budget |
|---|---|---|---|---|
| fixed | 0.00 | 157.7 | — | 0 |
| paced | 1.42 | 129.7 | 0.12 | 557 |
| RAEA, `beta` 0.2 / 0.3 / 0.4 | 1.09 / 1.62 / 2.15 | 136 / 126 / 115 | 1.00 | 51 / 76 / 101 |
| Reserve-only, `beta` 0.2 / 0.3 / 0.4 | 1.09 / 1.63 / 2.17 | 136 / 126 / 115 | 0.56 | 92 / 137 / 183 |
| RAEA without reserve | 0.00 | 157.7 | — | 0 |

**Pass** (best grid 2.15 against 1.42, ratio 1.51 >= 1.2). Attribution is already visible:
the reserve carries the whole predicted gain. The growth step and dual price add nothing over
reserve-only, and without the reserve RAEA exhausts exactly like fixed. The price does not slow
spending in the benign burst, because predicted growth is highest exactly when disagreements
are frequent.
