# Held-out-stake growth predictor: results (exploratory)

Protocol: `heldout_stake_growth_protocol.md` (frozen at commit a9d9bb3 before the run). Script
`scripts/run_heldout_stake_growth.py`; output `outputs/heldout_stake_growth/results.csv` (gitignored).
Pilot seeds 64100000-64100099, test seeds 65000000-65000099 (new). Constant q, no pacing, no reserve stop.

## Pre-stated criteria

| Criterion | Result | Met |
|---|---|---|
| >= 80% of defined cells at r >= 0.10 within 20% of predicted | 7 of 8 (87.5%) | yes |
| Median absolute relative error <= 20% | 3.3% (16 of 16 cells defined) | yes |
| Fewer than 70% of cells with measured below predicted | 56% | yes |

## Cells (predicted from the pilot cost law, measured with a stake fixed from the pilot)

| Setting | r | Predicted | Measured (95% interval) | Rel. error | In-sample best stake |
|---|---|---|---|---|---|
| G | 0.02 | 10.17 | 10.06 (6.24-21.22) | -1% | 6.83 |
| G | 0.05 | 10.20 | 11.39 (8.13-18.63) | +12% | 8.36 |
| G | 0.10 | 10.10 | 10.26 (8.45-12.91) | +2% | 9.33 |
| G | 0.20 | 5.04 | 4.97 (4.41-5.70) | -1% | 4.81 |
| H | 0.02 | 8.45 | 6.25 (no interval) | -26% | 4.48 |
| H | 0.05 | 8.49 | 7.50 (no interval) | -12% | 5.03 |
| H | 0.10 | 8.56 | 8.64 (6.31-13.65) | +1% | 6.45 |
| H | 0.20 | 5.08 | 4.92 (4.02-6.41) | -3% | 4.21 |
| I | 0.02 | 13.11 | 18.85 (no interval) | +44% | 5.54 |
| I | 0.05 | 13.16 | 30.58 (no interval) | +132% | 6.88 |
| I | 0.10 | 10.11 | 12.35 (no interval) | +22% | 6.35 |
| I | 0.20 | 5.05 | 4.88 (3.70-7.11) | -3% | 3.31 |
| J | 0.02 | 8.43 | 7.79 (6.11-10.37) | -8% | 6.95 |
| J | 0.05 | 8.44 | 8.33 (7.00-10.20) | -1% | 7.84 |
| J | 0.10 | 8.45 | 8.46 (7.56-9.61) | 0% | 8.36 |
| J | 0.20 | 5.02 | 4.92 (4.60-5.30) | -2% | 4.91 |

"No interval": some bootstrap resamples had a non-positive uniform mean growth, so a ratio interval is not defined.

## Reading

- All three criteria are met. With the stake fixed before the test stream, the measured ratio tracks q/r (median error 3.3%),
  while the in-sample best-stake endpoint stays 25-45% below it in nearly every cell. That supports the earlier diagnosis.
- Setting I is the exception: uniform growth there is barely positive, so the denominator is unstable and the ratio is
  over-measured (+44%, +132% at r = 0.02, 0.05; +22% at r = 0.10, the one r >= 0.10 miss). Treat I at low budgets as
  not informative about the ratio, not as support for it. Five cells have no bootstrap interval for the same reason.
- Per the reading rules, the held-out-stake estimator becomes the growth endpoint proposed for Workstream 2. The
  in-sample best-stake ratio is reported only as a secondary. No correction term was fitted.
- Limits: constant q and no pacing, so this validates the predictor, not the paced monitor; one generator; one fresh
  block. A third generator and the paced replay come in Workstream 3 and 2.
