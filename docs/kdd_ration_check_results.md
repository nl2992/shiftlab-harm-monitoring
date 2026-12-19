# Theorem 4(i) check (calibration-block seeds 72500000+10000*case+k, 1000 paths per case, family A, r = 10%, unit tariffs, n = 2400)

Per-case table: `kdd_ration_check.csv`. mean remaining budget E[R_t] against the straight-line plan B(n-t+1)/n at t = 600, 1200, 1800, 2300 (B = 240), and the fraction of paths that exhaust the budget before the horizon.

| scenario | d_max | assumption E[A P] <= d_max | E[R_t] vs plan at t = 600 / 1200 / 1800 / 2300 | exhausted paths |
|---|---|---|---|---|
| stable null (rho .08) | 0.5 | holds | 229 / 215 / 192 / 156 vs 180 / 120 / 60 / 10 | 0% |
| stable null | 0.1 | holds | 192 / 144 / 96 / 56 vs same plan | 0% |
| benign burst (rho .41 after 50%) | 0.5 | holds | 229 / 215 / 121 / 28 vs same plan | 33% |
| benign burst | 0.1 | VIOLATED (rho .41 > 0.1) | 192 / 144 / 8.6 / 0 vs same plan | 100% |

Reading: the guarantee holds in all three assumption-satisfying cases (every mean above the plan, by many standard errors) and fails exactly where the demand ceiling is violated: with d_max = 0.1 the burst exhausts the budget in 100% of paths and the expected remaining budget is 8.6 against a plan of 60 at t = 1800. It also shows the limit of an in-expectation guarantee: with d_max = 0.5 the expectation holds yet 33% of paths still exhaust the budget before the horizon (variance of the end-of-horizon spending). This is the mechanism behind the registered failure of fixed and paced gating under bursts: their implicit demand ceiling is the pre-burst rate.
