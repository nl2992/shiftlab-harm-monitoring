# Held-out-stake growth predictor: fresh-block validation protocol

Frozen before any run (commit precedes the results commit). Exploratory in status: constant query rate, no pacing,
no reserve stop, so it tests the growth predictor, not the monitor.

**Claim tested.** The gated/uniform growth ratio is q/r as a population quantity (exact grid calculation from
`growth_theory.py`), and is recovered by an estimator whose stake is fixed before the test stream. The in-sample
best-stake endpoint is biased against gating when labels are few (see `GENERAL_GROWTH_THEORY.md`).

**Generator and settings.** Second generator (`scripts/run_second_generator.py`), settings G, H, I, J, post-onset
events 1600-3199, tolerance 0.1, budgets r in {0.02, 0.05, 0.10, 0.20}, q = min(1, max(0.10, r/rho)).

**Seeds.** Pilot (stake choice and rho, cost law): 64100000-64100099, as before. Test: **65000000-65000099**,
never used before. Label coins: `default_rng(seed + 9173)` per stream, one draw per post-onset event, separate
streams for the two arms (`+1` for uniform).

**Predictor (frozen).** Per cell: rho and the pooled post-onset cost law from the pilot paths. Predicted ratio = exact
grid growth of gated (rho, q, bound 5/q + eps) over exact grid growth of uniform (rho=1, q=r, bound 5/r + eps), stakes
(0.05, 0.1, 0.2, 0.4, 0.8). The stake index of each arm is the argmax of its pilot expected growth.

**Estimator (frozen).** Ratio of means over the 100 test streams of realised mean log-growth at that fixed stake,
label coins sampled. Secondary: in-sample best-stake ratio (the earlier endpoint). Intervals: stream bootstrap, 10,000
resamples, seed 20261215. Cells where the uniform arm's mean growth is not positive are reported as undefined, not
dropped silently.

**Success (stated before running).**
1. At r >= 0.10 (8 cells), at least 80% of defined cells within 20% of predicted.
2. Median absolute relative error over all defined cells <= 20%.
3. No systematic over-prediction: fewer than 70% of defined cells have measured below predicted.

**Reading rules.** Pass 1-3: held-out stake becomes the registered growth endpoint for Workstream 2. Pass 1 only: scope
the claim to r >= 0.10. Fail: report that q/r is not recovered even with a held-out stake and do not add
a correction term fitted to this block.
