# Delay lead: confirmatory results (protocol kdd_delay_protocol.md; seeds 80,000,000+; 300 reps/cell)

Hard-budget violations (capped arms): 0 in 129600 rows.

## Family A, harmful_burst: detection by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.02 / 0.33 / 0.65 | 0.11 / 0.56 / 0.76 | 0.02 / 0.40 / 0.76 | 0.07 / 0.43 / 0.68 |
| de_cusum@mix | 0.25 / 0.43 / 0.61 | 0.14 / 0.38 / 0.48 | 0.02 / 0.20 / 0.42 | 0.01 / 0.10 / 0.39 |
| de_cusum@sr | 0.03 / 0.31 / 0.65 | 0.10 / 0.51 / 0.74 | 0.01 / 0.35 / 0.73 | 0.01 / 0.32 / 0.70 |
| fixed_reserve@sr | 0.06 / 0.37 / 0.88 | 0.06 / 0.37 / 0.89 | 0.06 / 0.42 / 0.87 | 0.07 / 0.38 / 0.88 |
| paced_gate@sr | 0.01 / 0.14 / 0.60 | 0.01 / 0.16 / 0.54 | 0.00 / 0.16 / 0.58 | 0.00 / 0.14 / 0.53 |
| full_feedback@mix | 0.54 / 0.49 / 0.51 | 0.47 / 0.53 / 0.53 | 0.47 / 0.49 / 0.51 | 0.44 / 0.43 / 0.46 |

## Family A, transient_harmful_burst: detection by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.00 / 0.02 / 0.04 | 0.02 / 0.09 / 0.13 | 0.00 / 0.01 / 0.10 | 0.01 / 0.07 / 0.10 |
| de_cusum@mix | 0.09 / 0.12 / 0.11 | 0.05 / 0.08 / 0.07 | 0.00 / 0.04 / 0.03 | 0.00 / 0.03 / 0.02 |
| de_cusum@sr | 0.01 / 0.04 / 0.04 | 0.07 / 0.14 / 0.12 | 0.02 / 0.11 / 0.11 | 0.00 / 0.09 / 0.10 |
| fixed_reserve@sr | 0.02 / 0.13 / 0.17 | 0.03 / 0.12 / 0.12 | 0.03 / 0.12 / 0.13 | 0.02 / 0.14 / 0.13 |
| paced_gate@sr | 0.00 / 0.01 / 0.09 | 0.00 / 0.01 / 0.05 | 0.00 / 0.00 / 0.05 | 0.00 / 0.01 / 0.05 |
| full_feedback@mix | 0.01 / 0.01 / 0.01 | 0.00 / 0.02 / 0.02 | 0.01 / 0.02 / 0.01 | 0.01 / 0.00 / 0.01 |

## Family A, benign_burst: budget exhausted by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.24 / 0.07 / 0.00 | 0.37 / 0.08 / 0.00 | 0.72 / 0.38 / 0.00 | 0.42 / 0.13 / 0.00 |
| de_cusum@mix | 0.15 / 0.05 / 0.00 | 0.19 / 0.06 / 0.00 | 1.00 / 0.19 / 0.00 | 1.00 / 0.34 / 0.00 |
| de_cusum@sr | 0.29 / 0.12 / 0.00 | 0.74 / 0.16 / 0.01 | 1.00 / 1.00 / 0.01 | 0.92 / 0.32 / 0.00 |
| fixed_reserve@sr | 1.00 / 1.00 / 0.72 | 1.00 / 1.00 / 0.77 | 1.00 / 0.99 / 0.71 | 1.00 / 1.00 / 0.72 |
| paced_gate@sr | 0.93 / 0.40 / 0.00 | 0.94 / 0.38 / 0.00 | 0.96 / 0.36 / 0.00 | 0.94 / 0.39 / 0.00 |
| full_feedback@mix | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |

## Family B, harmful_burst: detection by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.06 / 0.48 / 0.79 | 0.19 / 0.63 / 0.86 | 0.08 / 0.51 / 0.81 | 0.15 / 0.57 / 0.79 |
| de_cusum@mix | 0.25 / 0.56 / 0.68 | 0.14 / 0.48 / 0.62 | 0.03 / 0.25 / 0.57 | 0.01 / 0.14 / 0.42 |
| de_cusum@sr | 0.08 / 0.50 / 0.78 | 0.20 / 0.69 / 0.87 | 0.05 / 0.49 / 0.84 | 0.05 / 0.48 / 0.79 |
| fixed_reserve@sr | 0.13 / 0.51 / 0.94 | 0.11 / 0.56 / 0.94 | 0.14 / 0.59 / 0.93 | 0.13 / 0.50 / 0.91 |
| paced_gate@sr | 0.02 / 0.26 / 0.71 | 0.01 / 0.28 / 0.71 | 0.02 / 0.30 / 0.71 | 0.01 / 0.26 / 0.64 |
| full_feedback@mix | 0.64 / 0.66 / 0.62 | 0.61 / 0.62 / 0.56 | 0.66 / 0.62 / 0.62 | 0.53 / 0.54 / 0.55 |

## Family B, transient_harmful_burst: detection by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.00 / 0.06 / 0.12 | 0.02 / 0.12 / 0.28 | 0.00 / 0.05 / 0.19 | 0.01 / 0.10 / 0.20 |
| de_cusum@mix | 0.13 / 0.19 / 0.18 | 0.05 / 0.17 / 0.10 | 0.02 / 0.05 / 0.08 | 0.01 / 0.05 / 0.04 |
| de_cusum@sr | 0.04 / 0.13 / 0.14 | 0.08 / 0.27 / 0.27 | 0.03 / 0.21 / 0.26 | 0.06 / 0.19 / 0.18 |
| fixed_reserve@sr | 0.04 / 0.23 / 0.28 | 0.04 / 0.25 / 0.29 | 0.04 / 0.19 / 0.26 | 0.04 / 0.21 / 0.24 |
| paced_gate@sr | 0.00 / 0.03 / 0.12 | 0.00 / 0.02 / 0.13 | 0.00 / 0.04 / 0.14 | 0.00 / 0.01 / 0.12 |
| full_feedback@mix | 0.02 / 0.02 / 0.03 | 0.03 / 0.03 / 0.05 | 0.03 / 0.02 / 0.02 | 0.02 / 0.04 / 0.03 |

## Family B, benign_burst: budget exhausted by delay (5/10/20% budgets)

| arm | delay 0 | 5 | 25 | 100 |
|---|---|---|---|---|
| v2@sr | 0.20 / 0.04 / 0.00 | 0.40 / 0.05 / 0.00 | 0.63 / 0.27 / 0.01 | 0.42 / 0.10 / 0.01 |
| de_cusum@mix | 0.13 / 0.02 / 0.00 | 0.17 / 0.06 / 0.00 | 0.88 / 0.35 / 0.01 | 0.87 / 0.44 / 0.02 |
| de_cusum@sr | 0.31 / 0.10 / 0.02 | 0.62 / 0.17 / 0.00 | 0.99 / 0.95 / 0.01 | 0.79 / 0.35 / 0.02 |
| fixed_reserve@sr | 1.00 / 1.00 / 0.59 | 1.00 / 1.00 / 0.57 | 1.00 / 1.00 / 0.59 | 1.00 / 1.00 / 0.58 |
| paced_gate@sr | 0.89 / 0.37 / 0.00 | 0.92 / 0.31 / 0.00 | 0.88 / 0.32 / 0.00 | 0.87 / 0.32 / 0.00 |
| full_feedback@mix | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 |

## Gates

- G1 (A, harmful, 10%, delays 25+100): V2@sr - de_cusum@mix +0.263 [+0.220, +0.305]; need >= +0.10 and lower > 0 -> MET
- G2 (same cells): V2@sr - de_cusum@sr +0.082 [+0.040, +0.123]; need lower > 0 -> MET
- G3 (A, harmful, all delays>0 x all budgets): V2@sr - de_cusum@mix +0.181 [+0.164, +0.200]; need lower > 0 -> MET
- G4 (de_cusum@mix, A, harmful, 10%): delay 100 minus delay 0 -0.330 [-0.400, -0.260]; need <= -0.15 and upper < 0 -> MET
- G5 (A, benign burst, delays 25+100, all budgets): exhaustion V2 - de_cusum@mix -0.147 [-0.167, -0.127]; need <= +0.10 and 0 budget violations -> MET

**Lead CONFIRMED** (rule: G1, G2 and G4 must hold; G3, G5 qualify scope).

## Reading and limits
- The lead replicates on untouched seeds, and its size is stable: at a 10% budget in harmful bursts V2 - DE-CuSum(mix) is +0.26 over delays 25 and 100 (the exploratory run showed about +0.26-0.28).
- It is mostly a property of the pausing baseline on the mix engine: de_cusum@mix falls from 0.43 (delay 0) to 0.10 (delay 100) at 10% (G4, -0.33), while with the SR engine DE-CuSum falls only from 0.31 to 0.32/0.35 at 10%. Matching the engine (G2) cuts V2's advantage to +0.08 [+0.04, +0.12]; part of the lead was the engine, not the acquisition rule.
- V2 is not the best arm under delay: the calendar reserve detects more at a 20% budget (0.87-0.89 vs 0.68-0.76) and ties at 10%, but exhausts the budget on 99-100% of benign bursts. De-CuSum@sr exhausts on 100% of benign bursts at delay 25 and 10% budget (V2 0.38). At a 5% budget no capped arm exceeds 0.15 at delay >= 5.
- At delay 0 the confirmatory verdict is unchanged: de_cusum@mix is ahead of V2 (0.43 vs 0.33 at 10%).
- V2's benign-burst exhaustion is non-monotone in delay at 5% (0.37, 0.72, 0.42 at delays 5, 25, 100); we have no explanation and did not investigate.
- Family B (clustered, marginal-null only) shows the same pattern; descriptive.
- Not tested: a design built for delay (V2 was not), delays other than fixed ones, real data with delay, random or outcome-dependent delay.
