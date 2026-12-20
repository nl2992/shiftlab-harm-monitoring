# Exp C2 / V4 results (protocol kdd_expc2_protocol.md incl. amendment A4; seeds 77,000,000+ and 78,000,000+; 200 reps/cell)

Hard-budget violations (capped arms): part1 0 / 57600 rows, part2 0 / 12000 rows. Calibration (corrected V4): see section at the end.

## Detection, harmful burst (mean of budgets 5/10/20%)

| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |
|---|---|---|---|---|
| v4@sr | 0.048 | 0.040 | 0.047 | 0.042 |
| v2@sr | 0.342 | 0.345 | 0.313 | 0.327 |
| de_cusum@mix | 0.405 | 0.432 | 0.428 | 0.413 |
| fixed_reserve@sr | 0.442 | 0.473 | 0.465 | 0.455 |
| paced_gate@sr | 0.267 | 0.243 | 0.270 | 0.277 |
| full_feedback@mix | 0.488 | 0.545 | 0.502 | 0.500 |

## Detection, silent deterioration

| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |
|---|---|---|---|---|
| v4@sr | 0.122 | 0.133 | 0.142 | 0.125 |
| v2@sr | 0.788 | 0.797 | 0.805 | 0.765 |
| de_cusum@mix | 0.662 | 0.672 | 0.682 | 0.688 |
| fixed_reserve@sr | 1.000 | 1.000 | 1.000 | 0.998 |
| paced_gate@sr | 0.993 | 0.997 | 0.995 | 0.993 |
| full_feedback@mix | 0.852 | 0.870 | 0.870 | 0.853 |

## Budget exhausted, benign burst

| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |
|---|---|---|---|---|
| v4@sr | 0.075 | 0.092 | 0.092 | 0.082 |
| v2@sr | 0.102 | 0.098 | 0.102 | 0.105 |
| de_cusum@mix | 0.065 | 0.055 | 0.068 | 0.060 |
| fixed_reserve@sr | 0.915 | 0.907 | 0.913 | 0.922 |
| paced_gate@sr | 0.428 | 0.437 | 0.460 | 0.448 |
| full_feedback@mix | 0.000 | 0.000 | 0.000 | 0.000 |

## False alarms, benign burst

| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |
|---|---|---|---|---|
| v4@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| v2@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| de_cusum@mix | 0.003 | 0.000 | 0.002 | 0.000 |
| fixed_reserve@sr | 0.000 | 0.002 | 0.000 | 0.000 |
| paced_gate@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| full_feedback@mix | 0.000 | 0.002 | 0.000 | 0.000 |

## False alarms, stable null

| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |
|---|---|---|---|---|
| v4@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| v2@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| de_cusum@mix | 0.000 | 0.000 | 0.000 | 0.000 |
| fixed_reserve@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| paced_gate@sr | 0.000 | 0.000 | 0.000 | 0.000 |
| full_feedback@mix | 0.002 | 0.000 | 0.000 | 0.002 |

## Detection, harmful burst, by budget (5/10/20%)

| arm | corr 0 | corr 0.5 | corr 0.7 |
|---|---|---|---|
| v4@sr | 0.00 / 0.00 / 0.14 | 0.00 / 0.00 / 0.14 | 0.00 / 0.00 / 0.12 |
| v2@sr | 0.03 / 0.30 / 0.70 | 0.02 / 0.28 / 0.65 | 0.04 / 0.30 / 0.65 |
| de_cusum@mix | 0.20 / 0.46 / 0.56 | 0.22 / 0.45 / 0.61 | 0.21 / 0.44 / 0.58 |

## Pre-registered hypotheses

- H-V4a corr 0.5: V4 - V2 pooled harmful-burst detection -0.267 (95% CI [-0.300, -0.233]); need >= +0.10 with lower bound > 0 -> NOT MET
- H-V4a corr 0.7: V4 - V2 pooled harmful-burst detection -0.285 (95% CI [-0.317, -0.252]); need >= +0.10 with lower bound > 0 -> NOT MET
- H-V4b corr 0: detection V4 - V2 -0.293 [-0.327, -0.260], need lower bound > -0.05 -> NOT MET; benign exhaustion V4 - V2 -0.027 [-0.057, +0.002], need <= +0.05 (point) -> MET
- H-V4c (reported, no gate): V4 - de_cusum@mix pooled harmful-burst detection: corr 0.0: -0.357 [-0.395, -0.320]; corr 0.3: -0.392 [-0.430, -0.355]; corr 0.5: -0.382 [-0.423, -0.342]; corr 0.7: -0.372 [-0.410, -0.335]

## Part 2: further stress (descriptive; budgets 10% / 20%; V4 shown with an uninformative proxy)

| scenario / condition | arm | detection | benign-budget exhausted | false alarm |
|---|---|---|---|---|
| benign_then_harm / none | v2@sr | 0.23 / 0.61 | 0.50 / 0.03 | 0.000 |
| benign_then_harm / none | v4@sr | 0.00 / 0.13 | 0.51 / 0.01 | 0.000 |
| benign_then_harm / none | de_cusum@mix | 0.32 / 0.59 | 0.36 / 0.02 | 0.000 |
| benign_then_harm / none | fixed_reserve@sr | 0.09 / 0.70 | 0.91 / 0.29 | 0.000 |
| benign_then_harm / none | paced_gate@sr | 0.12 / 0.56 | 0.69 / 0.02 | 0.000 |
| benign_then_harm / none | full_feedback@mix | 0.36 / 0.34 | 0.00 / 0.00 | 0.000 |
| harm_recover_harm / none | v2@sr | 0.15 / 0.27 | 0.22 / 0.00 | 0.000 |
| harm_recover_harm / none | v4@sr | 0.00 / 0.01 | 0.10 / 0.00 | 0.000 |
| harm_recover_harm / none | de_cusum@mix | 0.20 / 0.29 | 0.17 / 0.00 | 0.000 |
| harm_recover_harm / none | fixed_reserve@sr | 0.14 / 0.46 | 0.85 / 0.00 | 0.000 |
| harm_recover_harm / none | paced_gate@sr | 0.04 / 0.23 | 0.48 / 0.00 | 0.000 |
| harm_recover_harm / none | full_feedback@mix | 0.08 / 0.09 | 0.00 / 0.00 | 0.000 |
| harmful_burst / k30 | v2@sr | 0.32 / 0.62 | 0.39 / 0.01 | 0.000 |
| harmful_burst / k30 | v4@sr | 0.01 / 0.15 | 0.39 / 0.00 | 0.000 |
| harmful_burst / k30 | de_cusum@mix | 0.43 / 0.55 | 0.20 / 0.00 | 0.000 |
| harmful_burst / k30 | fixed_reserve@sr | 0.42 / 0.90 | 0.57 / 0.07 | 0.000 |
| harmful_burst / k30 | paced_gate@sr | 0.15 / 0.66 | 0.34 / 0.00 | 0.000 |
| harmful_burst / k30 | full_feedback@mix | 0.51 / 0.58 | 0.00 / 0.00 | 0.000 |
| harmful_burst / thin0.5 | v2@sr | 0.34 / 0.62 | 0.31 / 0.00 | 0.000 |
| harmful_burst / thin0.5 | v4@sr | 0.00 / 0.12 | 0.40 / 0.00 | 0.000 |
| harmful_burst / thin0.5 | de_cusum@mix | 0.54 / 0.53 | 0.20 / 0.01 | 0.000 |
| harmful_burst / thin0.5 | fixed_reserve@sr | 0.44 / 0.90 | 0.56 / 0.07 | 0.000 |
| harmful_burst / thin0.5 | paced_gate@sr | 0.17 / 0.55 | 0.34 / 0.00 | 0.000 |
| harmful_burst / thin0.5 | full_feedback@mix | 0.56 / 0.48 | 0.00 / 0.00 | 0.000 |
| harmful_burst / dup2 | v2@sr | 0.33 / 0.65 | 0.37 / 0.00 | 0.000 |
| harmful_burst / dup2 | v4@sr | 0.00 / 0.07 | 0.40 / 0.00 | 0.000 |
| harmful_burst / dup2 | de_cusum@mix | 0.41 / 0.60 | 0.17 / 0.01 | 0.000 |
| harmful_burst / dup2 | fixed_reserve@sr | 0.51 / 0.90 | 0.49 / 0.07 | 0.000 |
| harmful_burst / dup2 | paced_gate@sr | 0.14 / 0.56 | 0.29 / 0.00 | 0.000 |
| harmful_burst / dup2 | full_feedback@mix | 0.56 / 0.49 | 0.00 / 0.00 | 0.000 |

## Calibration of corrected V4 (boundary burst, excess exactly eps, 3000 paths each; simultaneous CP upper bound over 4 cells)

| proxy corr | budget | alarms | rate | CP upper | violations |
|---|---|---|---|---|---|
| 0.0 | 0.1 | 0 | 0.0000 | 0.0015 | 0 |
| 0.0 | 0.2 | 1 | 0.0003 | 0.0021 | 0 |
| 0.5 | 0.1 | 0 | 0.0000 | 0.0015 | 0 |
| 0.5 | 0.2 | 0 | 0.0000 | 0.0015 | 0 |
