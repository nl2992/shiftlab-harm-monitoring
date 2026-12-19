# V4n results (protocol kdd_expc2_protocol.md amendment A5; seeds 79,500,000+; 200 reps/cell; family A; strong harm)

Budget violations: 0 / 16200 rows.

## Detection, harmful burst (5/10/20% | mean)

| arm | corr 0 | corr 0.5 | corr 0.7 |
|---|---|---|---|
| v4n@sr | 0.00 / 0.22 / 0.49 | mean 0.238 | 0.01 / 0.21 / 0.50 | mean 0.240 | 0.01 / 0.24 / 0.56 | mean 0.272 |
| v2@sr | 0.02 / 0.36 / 0.64 | mean 0.340 | 0.03 / 0.32 / 0.61 | mean 0.320 | 0.03 / 0.32 / 0.62 | mean 0.322 |
| de_cusum@mix | 0.24 / 0.47 / 0.60 | mean 0.440 | 0.24 / 0.43 / 0.52 | mean 0.397 | 0.21 / 0.46 / 0.58 | mean 0.418 |

## Detection, silent deterioration

| arm | corr 0 | corr 0.5 | corr 0.7 |
|---|---|---|---|
| v4n@sr | 0.69 / 0.67 / 0.72 | mean 0.695 | 0.67 / 0.68 / 0.73 | mean 0.692 | 0.69 / 0.72 / 0.78 | mean 0.728 |
| v2@sr | 0.81 / 0.81 / 0.81 | mean 0.815 | 0.81 / 0.76 / 0.80 | mean 0.788 | 0.78 / 0.78 / 0.81 | mean 0.790 |
| de_cusum@mix | 0.62 / 0.69 / 0.66 | mean 0.655 | 0.64 / 0.62 / 0.69 | mean 0.652 | 0.65 / 0.68 / 0.65 | mean 0.655 |

## Budget exhausted, benign burst

| arm | corr 0 | corr 0.5 | corr 0.7 |
|---|---|---|---|
| v4n@sr | 0.23 / 0.07 / 0.00 | mean 0.100 | 0.23 / 0.05 / 0.00 | mean 0.092 | 0.25 / 0.04 / 0.00 | mean 0.097 |
| v2@sr | 0.23 / 0.07 / 0.00 | mean 0.098 | 0.20 / 0.05 / 0.00 | mean 0.085 | 0.31 / 0.05 / 0.00 | mean 0.120 |
| de_cusum@mix | 0.13 / 0.06 / 0.00 | mean 0.062 | 0.10 / 0.05 / 0.00 | mean 0.050 | 0.14 / 0.05 / 0.00 | mean 0.063 |

## Gates (A5)

- H-V4a corr 0.5: V4n - V2 -0.080 [-0.113, -0.048] need >= +0.10 and lower bound > 0 -> NOT MET
- H-V4a corr 0.7: V4n - V2 -0.050 [-0.083, -0.015] need >= +0.10 and lower bound > 0 -> NOT MET
- H-V4b corr 0: V4n - V2 -0.102 [-0.135, -0.068] need lower bound > -0.05 -> NOT MET
- (no gate) corr 0.0: V4n - de_cusum@mix -0.202 [-0.247, -0.158]
- (no gate) corr 0.5: V4n - de_cusum@mix -0.157 [-0.198, -0.115]
- (no gate) corr 0.7: V4n - de_cusum@mix -0.147 [-0.188, -0.107]

## Calibration of V4n (boundary burst, 3000 paths, simultaneous CP upper over 4 cells)

| corr | budget | alarms | rate | CP upper | violations |
|---|---|---|---|---|---|
| 0.0 | 0.1 | 2 | 0.0007 | 0.0027 | 0 |
| 0.0 | 0.2 | 9 | 0.0030 | 0.0061 | 0 |
| 0.5 | 0.1 | 1 | 0.0003 | 0.0021 | 0 |
| 0.5 | 0.2 | 5 | 0.0017 | 0.0042 | 0 |
