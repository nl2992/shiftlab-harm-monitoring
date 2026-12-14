# Paper 3 phase report: pathwise harm budget (M8)

**Outcome (2026-12-13): evidenced NO-GO at WP4.** Reserve-aware evidence allocation (RAEA)
gains in the registered late-onset burst cell but fails the non-degradation rule, and its gain
does not survive onsets away from its release schedule. The verdict rests on the reserve alone:
the reserve-only ablation, which has no growth step, also fails. The algorithm track stops before null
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
| WP4 development grid | **Failed** | Best +16 points in S3 at 5% (0.24 vs 0.08). Reserve-only: +12 in S3, but -16 / -34 / -12 in S5 at 2 / 5 / 10%. Growth-step configurations also lose 46 points in S1 (growth defect, point 3) |
| WP4 misaligned onsets | **Failed** | Over 12 cells, `raea_b40_k50` is worse in 8 (largest loss -27), better in 3 (at most +7); reserve-only worse in 8 (largest loss -54) |
| WP5 null calibration, confirmation | Null run descriptively; confirmation not run | Gate not met. Descriptive null: all 20 arms pass A3.3 (worst bound 4.26%); see [wp5_wp6_descriptive.md](wp5_wp6_descriptive.md). Confirmation blocks unopened |
| WP6 real data, manuscript | Real data run descriptively; manuscript outlined | On a fresh (unregistered) EIA snapshot the budget never binds; RAEA misses the one alarming path (CISO 2026) that every started incumbent catches. Outline in `papers/paper3_pathwise_harm_budget/manuscript_outline.md` |

## What was learned

1. **The failure is when the money is spent, not a diluted bound.** Post-onset log-evidence
   per label dollar is nearly flat across post-onset `q` from 0.12 to 0.99. Arms differ in
   the dollars left after onset (S3 at 5%: paced 23, oracle 154). The plan's
   exhaustion-versus-dilution framing should become exhaustion versus *timing*. Dilution is a
   second-order effect (about 15% per dollar at `q = 0.12`).
2. **A reserve is a prior on onset time.** A rule that does not know the onset can only shift
   spending earlier or later. Reserve-only numbers isolate the effect: +12 in S3 at 5%, but
   -34 in S5 at 5% and -54 in `S3_early` at 10%, and only 0 to -7 in S1. The reserve costs
   nothing when the onset is early enough for the active budget to cover it. It costs a lot
   when harm starts after the active budget has drained but before the release. The release
   schedule worked in S3 because its 0.75 T edge coincided with the onset.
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

A prior or forecast on onset time that the monitor is entitled to, for example a deployment
calendar or a model update known in advance. The oracle's gap of up to about 90 detection
points is the value of knowing the onset *exactly* (it spends nothing until the true onset).
It is an upper limit, not what a hazard prior would recover; how much a realistic prior
recovers is untested. Without such information, these results suggest that allocation alone
gives no uniform improvement.
