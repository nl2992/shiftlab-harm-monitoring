# Paper 3 phase report: pathwise harm budget (M8)

**Outcome (2026-12-13): evidenced NO-GO at WP4.** Reserve-aware evidence allocation (RAEA)
gains in the registered late-onset burst cell but fails the non-degradation rule, and its gain
does not survive onsets away from its release schedule. The algorithm track stops before null
calibration and confirmation. The confirmation seed blocks are unopened.

Branch `paper3-pathwise-harm-budget`, based on `ffdbe5d` (PR #1 head). Records:
[charter](charter.md) (amendments A1-A3), [idea evaluation](idea_evaluation.md),
[literature audit](literature_audit.md), [theory note](theory.md),
[WP1 and pre-screen](wp1_results.md), [WP4](wp4_results.md).

## Work packages

| WP | Status | Result |
|---|---|---|
| WP0 charter | Done | Frozen before any comparison. Seed blocks moved to a 65M family because the plan's pilot block collides with `precheck_second_generator.py` |
| WP1 failure modes | Passed | S3 at 5%: fixed exhausts before onset on 100% of streams; paced survives at `q = 0.12`; oracle 0.97 against the best incumbent 0.08 |
| WP2 literature and theory | Done; narrowing applied | Components credited to Chernoff/WCC (growth), DE-CuSum (evidence-triggered sampling), dual pacing (price). T1 and T2 are standard. T3 not proved. Remark: pricing with the *current* tariff breaks validity under the population null |
| WP3 implementation | Done | `src/shiftlab/dive/pathwise_budget.py`. Tests: exact agreement with registered `replay_gated` and the registered policies, zero overspend (including adversarial tariffs), reserve accounting, no lookahead (future and current-event perturbation), support bounds, Monte Carlo `E[E_T] <= 1` at the boundary null |
| WP4 pre-screen | Passed (1.51x) | Gain attributable to the reserve alone |
| WP4 development grid | **Failed** | Best +16 points in S3 at 5% (0.24 vs 0.08), but -46 points in S1 and -10 to -34 points in S5 |
| WP4 misaligned onsets | **Failed** | Worse than the strongest incumbent in 5 of 6 rows, by up to 23 points |
| WP5 null calibration, confirmation | Not run | Gate not met |
| WP6 real data, manuscript | Not run | Algorithm track stopped. The EIA prospective window also needs the raw archive, which is not on this machine |

## What was learned

1. **The failure is when the money is spent, not a diluted bound.** Post-onset log-evidence
   per label dollar is nearly flat across post-onset `q` from 0.12 to 0.99. Arms differ in
   the dollars left after onset (S3 at 5%: paced 23, oracle 154). The plan's
   exhaustion-versus-dilution framing should become exhaustion versus *timing*. Dilution is a
   second-order effect (about 15% per dollar at `q = 0.12`).
2. **A reserve is a prior on onset time.** Any rule that does not know the onset can only
   shift spending earlier or later. RAEA's reserve buys late-onset power with early-onset power
   (S3 +16, S5 -10 to -34, `S3_early` -17). The release schedule worked in S3 because its 0.75 T
   edge coincided with the onset.
3. **A growth-maximising allocator can starve itself.** Planning at the posterior-mean stake
   under a weak alternative predicts negative growth at the base rate. It then samples almost
   nothing and detects 0.01 where fixed allocation detects 0.47 (S1). This affects any use of
   `ExactMixtureGrowthQueryPolicy`-style planning when the per-event excess is small.
4. **Validity caution worth reporting.** An allocation that prices labels with the current
   tariff (as the plan's objective `lambda_t C_t q` suggests) or reacts to the current
   disagreement flag is not valid under `E[D_t | F_{t-1}] <= eps` (theory note, Remark 1).
5. **The engine matters more than the allocation for late harm.** With the plain engine, no
   arm detects late harm below a 20% budget. The started mixture is what makes late detection
   possible at all.

## Ledger update

M8 (burst-robust allocation over time) now has a registered test and a failure: the reserve
mechanism is a timing prior, and no configuration beats the strongest incumbent without
degrading another onset regime.

## What would be needed to reopen

A prior or forecast on onset time that the monitor is entitled to: for example a deployment
calendar, or a model update known in advance. With such a prior the problem becomes
allocation against a known hazard, which the oracle results show is worth up to about 90
detection points. Without one, the results here suggest there is no uniform improvement to be
had from allocation alone.
