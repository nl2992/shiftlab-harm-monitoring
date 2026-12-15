# General growth theory (Phase 1, in progress)

Code: `src/shiftlab/dive/growth_theory.py`; tests: `tests/test_growth_theory.py` (7 tests).

## Setting
Event t has disagreement A_t = 1{pi_t(X_t) != pi_ref,t(X_t)} and paired cost D_t = c(pi_t) - c(pi_ref), with
A_t = 0 implying D_t = 0 (common outcome). Label coin L_t ~ Bernoulli(q_t), q_t predictable. Increment:

    Z_t = -eps + A_t L_t D_t / q_t,   wealth factor 1 + lam Z_t,  H0: E[D_t | F_{t-1}] <= eps.

Uniform HT without proxy is the same increment with every event treated as a disagreement (D may be 0) and q = r.

## Exact one-event growth
With rho = P(A=1) and d the law of D given A=1, queried disagreements have probability rho*q:

    G(lam) = (1 - rho q) log(1 - lam eps) + rho q E_d[ log(1 + lam (d/q - eps)) ],  0 <= lam < 1 / max(eps, max_d(eps - d/q)).

Over a horizon with (rho_t, q_t, d_t) and one common stake: G_T(lam) = sum_t G_t(lam) (`cumulative_growth`).
This covers time-varying disagreement and the support-bound limit on the stake in one expression.

## Small-signal approximation
G* ~ mu^2 / (2 E[Z^2]), mu = rho E[d] - eps. For gated vs uniform at the same mu this gives the ratio
E[Z_u^2]/E[Z_g^2] ~ q/r when the eps terms are small.

## Findings so far (exploratory, numerical, not yet on real streams)
- Exact G matches a 400k-event Monte Carlo within 4e-4 (test).
- The approximation is within 10% for modest effects (d ~ N(0.12, 0.3), rho 0.5: ratio 0.94) but 30-40% low
  when the effect is large and the stake sits at the support-bound limit (rho 0.05, d ~ N(0.45, 0.3): 0.61;
  d ~ N(1.0, 0.8): 0.71). Condition for use: optimal stake well inside the admissible range.
- Exact gated/uniform ratio is within 30% of q/r for rho=0.05, d ~ N(1, 0.8), eps 0.005, r in {0.05, 0.2}.
- Earlier record: the full growth calculation on the second-generator pilot paths agreed with q/r within 2%,
  so a better closed form alone does not explain the second-generator shortfall. The next step is to feed the
  actual conditional cost law from those streams (post-onset, per stream) through `optimal_growth` and compare
  against realised monitor growth to separate approximation error, pilot-estimation error and sampling noise.

## Not done
Second-generator diagnosis (skew, clustering, finite horizon, between-stream heterogeneity), fresh-stream
validation of an improved predictor, a manuscript proposition.
