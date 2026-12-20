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

## Second-generator diagnosis, step 1 (exploratory, pilot seeds 64100000-64100099, no monitor)
Script: `scripts/diagnose_second_generator_growth.py`; output `outputs/second_generator_diagnosis/diagnosis.csv`.
Exact gated/uniform growth ratio, computed from the pooled post-onset cost law of the pilot paths, with the
replay's stake grid and bounds (lam = s/(5/q+eps)):
- Continuous-stake exact ratio and grid-stake exact ratio both equal q/r to within about 1% in all 16 cells
  (e.g. G r=0.02: 10.18 vs 10.15; I r=0.02: 13.12 vs 13.07; H r=0.2: 5.05 vs 5.00).
- So the stake grid, the support bound, the epsilon terms and the shape of the conditional cost law
  (skew from -0.62 to +0.09) do not explain the second-generator shortfall. Setting J has the most skew and fits
  best, so skew is not the cause either.
- Measured per-stream ratios (100 streams per cell) are 3.2-11.2 against q/r 5-13, with the fresh block lower
  than the first in most cells. The population-level theory is fine; the gap is between the population
  quantity and what 1600 post-onset events with a few dozen labels give per stream.
- Next test: finite-horizon sampling. Separate coin noise (enumerate the coin as `stake_growth` does) from path
  noise (stream to stream), and check in-sample best-stake selection bias, on the fresh seeds.
Status: hypothesis "approximation error" rejected; "finite-sample/in-sample maximisation" untested.

## Second-generator diagnosis, step 2: finite-horizon sampling (exploratory, fresh block seeds 64300000-64300099)
Script: `scripts/diagnose_second_generator_finite.py`; output `outputs/second_generator_diagnosis/finite_horizon.csv`.
Constant q (no pacing, no reserve stop), 1600 post-onset events per stream, medians over the 16 cells:

| Estimator | Median ratio | What it keeps |
|---|---|---|
| q/r | 8.37 | prediction |
| E1 path only (coin enumerated, best stake from each stream's expected growth) | 8.40 | stream-to-stream path noise |
| E3 coin sampled, one population stake per arm | 8.41 | + label-coin noise |
| E2 coin sampled, in-sample best stake per stream | 6.35 | + in-sample stake selection |
| measured (replay with pacing and reserve stop) | 5.09 | + pacing, prefix truncation |

Reading: path noise and coin noise leave the ratio at q/r. The drop comes from taking the best stake in-sample on each
stream (about 25%), and a further drop comes from pacing and the reserve-stop prefix. In-sample selection helps the
uniform arm more than the gated arm, so the per-stream "best fixed-stake growth" endpoint is biased against gating
when labels are few. Caveats: setting I at r<=0.05 has near-zero uniform growth and ratios of 20-51 under E3, so
means are unreliable there (medians used); the pacing/prefix share is the difference E2 to measured and was not isolated.

Consequences for the confirmatory design (Workstream 2): estimate growth with a stake fixed before the test stream
(pilot-chosen or cross-fitted) and report the in-sample-best-stake endpoint only as a secondary; and pre-register q/r
as a population quantity, not a per-stream one. Conditional-tree outcome for A5: "Partially" -- q/r is exact at the
population level, the shortfall is an estimator artefact. This is exploratory and not yet checked on a new block.
