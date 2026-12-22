# Theorem 2 numerics (information bound for finite label budgets)

Least-favourable null: excess exactly eps=0.1. Constant-excess alternatives (weak 0.14, moderate 0.20, strong 0.30). c=5, alpha=0.05, harm interval L=1200 events (horizon 2400, onset 50%).
kappa(rho) = KL(Bern(p1)||Bern(p0)) per bought label with p = (1 + e/rho)/(c+1). Required labels for power x: kl(x, alpha)/kappa. Max power with N labels: largest x with kl(x,alpha) <= N kappa.

## Labels needed in the harm interval, by disagreement rate

| rho | harm | kappa (nats/label) | labels for 50% | 80% | 90% | disagreements in interval (rho L) | max power with all rho L labels |
|---|---|---|---|---|---|---|---|
| 0.05 | weak | 0.03599 | 23 | 53 | 66 | 60 | 0.86 |
| 0.05 | moderate | 0.24259 | 3 | 8 | 10 | 60 | 1.00 |
| 0.08 | weak | 0.01446 | 57 | 132 | 164 | 96 | 0.67 |
| 0.08 | moderate | 0.08879 | 9 | 21 | 27 | 96 | 1.00 |
| 0.08 | strong | 0.36267 | 2 | 5 | 7 | 96 | 1.00 |
| 0.12 | weak | 0.00705 | 118 | 270 | 337 | 144 | 0.56 |
| 0.12 | moderate | 0.04256 | 20 | 45 | 56 | 144 | 1.00 |
| 0.12 | strong | 0.16436 | 5 | 12 | 14 | 144 | 1.00 |
| 0.25 | weak | 0.00194 | 428 | 984 | 1226 | 300 | 0.41 |
| 0.25 | moderate | 0.01171 | 71 | 163 | 203 | 300 | 1.00 |
| 0.25 | strong | 0.04473 | 19 | 43 | 53 | 300 | 1.00 |
| 0.41 | weak | 0.00079 | 1052 | 2415 | 3010 | 492 | 0.33 |
| 0.41 | moderate | 0.00481 | 173 | 396 | 494 | 492 | 0.90 |
| 0.41 | strong | 0.01851 | 45 | 103 | 128 | 492 | 1.00 |
| 0.6 | weak | 0.00039 | 2137 | 4906 | 6115 | 720 | 0.28 |
| 0.6 | moderate | 0.00238 | 349 | 801 | 998 | 720 | 0.75 |
| 0.6 | strong | 0.00923 | 90 | 206 | 257 | 720 | 1.00 |

## Finite budget: max power by label cap (strong harm, rho=0.41), any policy and any evidence engine

| labels available in interval N | nats = N kappa | power ceiling |
|---|---|---|
| 25 | 0.46 | 0.36 |
| 50 | 0.93 | 0.53 |
| 100 | 1.85 | 0.79 |
| 200 | 3.70 | 1.00 |
| 240 | 4.44 | 1.00 |
| 480 | 8.88 | 1.00 |

## Check on an oracle likelihood-ratio test (N labels, p0 -> p1; moderate harm, rho=0.41)

Bound requires kl(power, alpha_actual) <= N kappa for ANY level-alpha test.

| N | alpha actual | power | kl(power, alpha) | N kappa | holds |
|---|---|---|---|---|---|
| 50 | 0.042 | 0.155 | 0.097 | 0.240 | yes |
| 100 | 0.031 | 0.194 | 0.206 | 0.481 | yes |
| 173 | 0.038 | 0.319 | 0.442 | 0.832 | yes |
| 300 | 0.042 | 0.490 | 0.880 | 1.443 | yes |
| 500 | 0.042 | 0.676 | 1.527 | 2.404 | yes |
| 1000 | 0.043 | 0.913 | 2.578 | 4.808 | yes |

## Note (2026-12-22, P0.4): which number is a bound
At rho 0.41, strong harm (kappa 0.01851), alpha 0.05, power 0.9: one episode needs at least kl/kappa = 128 labels (table above) and two episodes at once need at least 2kl/kappa = 257 labels (`scripts/check_frontier_bound.py`). These are information-theoretic necessary bounds. The 240 labels per episode (480 for both) are the cost of a fixed-sample exact randomised test at equal allocation (docs/kdd_frontier_raw.txt): an oracle benchmark, not a bound, and not binding on adaptive acquisition.
