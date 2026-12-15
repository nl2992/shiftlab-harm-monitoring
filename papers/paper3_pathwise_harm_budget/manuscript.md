# When the Labels Run Out: Budget Timing, Not Evidence Dilution, Limits Anytime-Valid Monitoring of Decision Harm

## Abstract

Deployed decision systems are increasingly audited by anytime-valid sequential tests that
request costly ground-truth labels only where a deployed policy and a reference policy
disagree. In practice the labelling budget is a hard dollar cap, disagreement rates surge
during benign bursts, and harm often begins late. We formalise this setting as a gated
Horvitz-Thompson betting e-process under a pathwise budget constraint, give a predictable
guard that makes the cap hold on every sample path without affecting validity, and show that
a natural cost-aware rule, pricing each label at its current tariff, silently breaks the
false-alarm guarantee. We then ask what limits detection. The conventional explanation is
that lowering the query rate to stretch the budget inflates the importance-weighted support
bound and dilutes evidence. On a registered simulation benchmark this explanation fails: the
log-evidence gained per post-onset label dollar is nearly constant for query rates between
0.12 and 0.99. What separates monitors is how many dollars remain when harm begins: 23 for a
paced allocator against 154 for an onset-aware oracle, which turns 0.08 detection into 0.97.
We test whether a reserve-and-release allocator can recover this gap without knowing the
onset. A pre-registered reserve-aware allocator gains 16 detection points (95% CI 6 to 26) in
the registered late-burst cell, but ablations and onsets placed away from its release
schedule show that the gain is a bet on onset timing: the reserve alone loses 34 points when
harm starts at the beginning of a burst, and the allocator is worse than the strongest
incumbent in 8 of 12 misaligned-onset cells. All twenty monitor configurations hold their false-alarm guarantee at 2,000 streams per null cell. On
real electricity-reserve decisions the budget never binds, and the growth-maximising allocator
misses the one path on which every started incumbent alarms. Budgeted harm monitoring is
therefore limited by information about when harm starts, not by how labels are spent within
a window.

## 1. Introduction

A model that drives decisions, such as procuring electricity reserve when forecast demand is
high, can degrade in a way that is visible only in its decisions. The harm that matters is
there: whether the deployed policy now costs more than a
reference policy would. Anytime-valid sequential tests based on betting
[1, 2] are a natural tool for watching such harm, because they allow the monitor to look
after every event and to stop at any time while keeping the false-alarm probability below a
chosen level. Recent work extends these tests to settings where labels are expensive and must
be requested selectively, by querying with a predictable probability and correcting by
inverse weighting [3, 4]. When the deployed and reference policies agree, the paired cost
difference is zero and needs no label; a monitor can therefore restrict its queries to
disagreements.

Real deployments add a constraint that this line of work handles only in expectation: the
label budget is a hard dollar cap. Expected-budget designs [3, 5] can overspend on a bad path;
designs with a hard cap stop testing when the money is gone [6]. Two further features make
the cap bite. Disagreement rates are not stationary: a benign burst, in which the two policies disagree
more often without the deployed one being worse, can multiply the number of events that
request labels. Harm can also start late. A fixed query rate then spends the budget
on the burst and has nothing left when harm arrives. Pacing the rate to the recent spend
avoids exhaustion, but it lowers the query probability during the burst, which inflates the
support bound of the importance-weighted increment and, by the standard argument, weakens each
bet. This exhaustion-versus-dilution tension is the received explanation for why budgeted
monitors miss late harm, and it suggests an obvious remedy: allocate the budget over time so
that the monitor neither runs dry nor dilutes.

This paper tests that explanation and that remedy, and finds both wanting. Our contributions
are as follows.

1. **A pathwise-budget formulation with a validity pitfall.** We state the monitoring problem
   with an almost-sure dollar cap, time-varying tariffs and a query-rate-dependent support
   bound, and give a predictable guard under which the cap holds on every path and the
   e-process remains valid at every stopping time (Section 3). We show that the cost-aware
   rule that the setting invites, pricing each label at its current tariff or reacting to the
   current disagreement flag, makes the increment's normalised mean positive at the boundary
   null and so breaks validity (Remark 1). Our implementation is tested against this
   failure.
2. **Exhaustion is a timing problem, not a dilution problem.** On a registered benchmark, the
   log-evidence a monitor earns per post-onset label dollar is nearly independent of its query
   rate, from 0.12 to 0.99. Monitors differ almost entirely in the dollars that remain after
   onset (Section 5.3). An oracle that spends nothing before onset detects 0.97 where the best
   onset-agnostic monitor detects 0.08, which bounds the value of onset information at about
   89 detection points.
3. **Reserves are onset priors.** A pre-registered reserve-aware allocator that combines a
   released reserve, evidence-triggered release, information-maximising rate choice and a dual
   budget price gains in the registered late-burst cell, but each source of its gain is
   matched by a loss in another onset regime. Ablations attribute the gain to the reserve and
   the main early-onset loss to the information-maximising step (Sections 5.4-5.5).
4. **Validity and real data.** All twenty monitor configurations pass a Bonferroni-corrected
   null calibration at 2,000 streams per cell (Section 5.6). On real electricity-reserve
   decisions the budget is slack, and the allocator misses a real harm signal that every
   started incumbent detects (Section 5.7).

The result is a negative one for allocation and a positive one for diagnosis: under a hard
budget, what limits detection is knowledge of when harm starts, and no amount of
redistribution within the horizon substitutes for it.

## 2. Related work

**Observation control in change detection.** Data-efficient quickest change detection trades
detection delay against the fraction of observations taken, by skipping observations while the
detection statistic is low [7, 8]. Sampling policies with switching costs [9], bandit
formulations that choose which stream components to observe [10], and controlled sensing,
which chooses actions to maximise estimated divergence [11, 12], extend this programme. These
methods assume parametric pre- and post-change laws and constrain the observation fraction in
expectation; none has a hard spend cap, a horizon-wide reserve or a test statistic whose
scale depends on the sampling rate. The evidence-triggered and information-maximising
components of the allocator we evaluate are taken from this line of work.

**Anytime-valid inference with adaptive labelling.** Betting confidence sequences for bounded
means [1] and importance-weighted anytime-valid inference for off-policy evaluation [4]
provide the engine. Active, anytime-valid risk-controlling prediction sets [3] use a
predictable labelling policy, an expected label budget and a labelling floor; our validity
argument follows theirs. Active sequential two-sample testing [6] imposes a hard label budget
and retains the null when it is exhausted, rather than allocating against a late change.
Active statistical inference [5] chooses labels for fixed-sample inference under an expected
budget. Sequential audits by betting [13], tests for harmful distribution shift [2] and
monitoring of risk violations under unknown shift [14] assume full labels.

**Online allocation under budgets.** Bandits with knapsacks [15] and their non-stationary
extension [16] analyse reward collection under resource constraints, and dual mirror descent
[17, 18] gives the dual pacing update that our allocator uses. Online convex optimisation
with long-term constraints [19] allows violations on average. In all of these the reward of
spending is observed; in monitoring the reward is evidence whose value depends on whether harm
has started, which is why a regret analysis does not transfer directly (Section 6).

Among the works retrieved, none analyses how the choice of query rate over time trades budget
exhaustion against inflation of a betting e-process's support bound. That trade-off is the
one we measure.

## 3. Problem and monitor

**Events and labels.** Events arrive at `t = 1, ..., T`. At each event the deployed and
reference policies act; `A_t` indicates disagreement and `D_t` is the paired cost difference
(deployed minus reference), with `|D_t| <= M` and `D_t = 0` when `A_t = 0`. Observing `D_t`
requires a label that costs a tariff `C_t <= C_max`. A query coin `U_t`, uniform and
independent of the event, sets `Q_t = A_t 1{U_t < q_t}`. `F_{t-1}` holds validation data and,
for earlier events, `A_s`, `C_s`, `Q_s` and `D_s` when queried.

**Hypothesis.** The monitor tests `H0: E[D_t | F_{t-1}] <= eps` at level `alpha`: on average,
the deployed policy costs at most `eps` more than the reference per event.

**E-process.** The Horvitz-Thompson increment is `Z_t = -eps + Q_t D_t / q_t`, with predictable
bound `B_t = M / q_t + eps`. For a stake `lambda`, wealth is
`W_t = prod_{s <= t} (1 + beta_s lambda Z_s / B_s)`, where `beta_s` is zero when the monitor
skips. The plain engine is a fixed mixture over stakes; the started engine also mixes over
prespecified start times, so that evidence accumulated before a late onset does not have to
overcome the drift of earlier events.

**Budget.** The total spend `S_T = sum_t C_t Q_t` must satisfy `S_T <= B` on every path.

**Theorem 1 (validity).** If `q_t`, `beta_t` and `B_t` are `F_{t-1}`-measurable, then under `H0`
every fixed mixture of `W_t` over stakes and start times is a nonnegative supermartingale, and
`P(sup_t E_t >= 1/alpha) <= alpha`, including when the monitor stops because the budget is
spent.

The proof is the standard predictable inverse-weighting argument [3, 4]:
`E[Q_t D_t / q_t | F_{t-1}] = E[D_t | F_{t-1}]`, the factor lies in `[1 - lambda, 1 + lambda]`,
and predictability of `beta_t` and `B_t` carries the inequality through the normalisation.

**Theorem 2 (pathwise feasibility).** If a query at `t` is possible only when
`B - S_{t-1} >= C_max`, then `S_T <= B` surely. The guard is predictable, so a skip contributes
the factor 1 and Theorem 1 is unaffected. It leaves at most `C_max` of the budget unspent.

**Remark 1 (pricing at the current tariff breaks validity).** The setting invites a cost-aware
query rule: query less when the current label is expensive, or query only when the current
event is a disagreement and size the bet accordingly. Suppose the query rate, and hence the
bound, depends on `A_t`, with bounds `B^0` on agreements and `B^1` on disagreements. Then
`E[Z_t / B_t | F_{t-1}] = -eps P(A_t = 0) / B^0 + (E[A_t D_t] - eps P(A_t = 1)) / B^1`. At the
boundary `E[A_t D_t] = eps` this equals `eps P(A_t = 0) (1/B^1 - 1/B^0)`, which is positive
whenever `B^1 < B^0`. The same holds for `q_t = q(C_t)` whenever the cost on disagreements
correlates with the tariff. A rule that maximises growth minus `lambda_t C_t q` with the
current tariff therefore tests the stronger null `E[D_t | F_{t-1}, C_t] <= eps`, not `H0`.
Skipping on a predictable condition is free; skipping on the current tariff is selection. All
allocators below price labels with the validation mean tariff and a past disagreement rate, and
our test suite checks that the query rate is unchanged when the current `A_t`, `C_t` or `D_t`
is perturbed.

## 4. Allocators

All allocators run with both engines, on common streams, common query coins and the common
guard.

- **Fixed.** A constant query rate matched to the budget on validation data.
- **Paced.** The rate that would spend the budget at the observed spend rate over the last 200
  events, clipped to `[0.10, 1]`.
- **Evidence-directed.** Raises the rate as the e-process grows.
- **Exact growth.** Chooses the rate that maximises predicted one-step log growth under a
  frozen alternative, with a dual fitted to the fixed rate.
- **DE on-off.** In the style of data-efficient change detection [8]: half the fixed rate while
  the log e-value is at most zero, twice the fixed rate otherwise.
- **Reserve-aware evidence allocation (RAEA).** Reserves a fraction `beta` of the budget and
  releases one third, two thirds and all of it at 50%, 75% and 90% of the horizon, or earlier
  when the log e-value reaches `kappa log(1/alpha)`. Within the released budget it chooses the
  rate from a grid by maximising predicted log growth under the frozen alternative minus a dual
  price times the predicted spend; the price is updated by dual subgradient steps against a
  linear spending envelope [17].
- **Oracle.** Knows the onset and the rate schedule, spends nothing before onset and then uses
  the constant rate that exhausts the budget at the horizon. It is a reference, not a monitor.
- **Full feedback.** Labels every disagreement with no budget.

The RAEA design was frozen in a charter before any allocator was compared. Its development
grid varied only `beta in {0.2, 0.3, 0.4}` and `kappa in {0.25, 0.5}`, and three ablations were
registered: time-only release, no reserve, and reserve-only (a fixed rate inside the released
budget, with no growth step and no price).

## 5. Experiments

### 5.1 Benchmark

Each stream has `T = 3200` events preceded by 400 validation events, with `M = 5`,
`eps = 0.1`, `alpha = 0.05`, stakes `{0.05, 0.1, 0.2, 0.4, 0.8}`, started-engine starts every 400
events and `C_max = 2.5`. Tariffs are `0.5 + Beta(2, 2)`. The disagreement rate is 0.09 at base
and 0.42 during bursts. After onset the mean paired cost on a disagreement is 2.0, the smallest
value in a pre-registered grid at which the oracle detects at least 90% at a 5% budget in the
primary cell; the growth-based allocators plan under a frozen alternative mean of 1.5. The
budget is `b` times the mean validation tariff times `T`, so a 5% budget is 160 dollars.

| Cell | Disagreement | Harm onset |
|---|---|---|
| S1 | Stable | 800 |
| S2 | Stable | 2400 |
| **S3 (primary)** | Burst from 1600 | 2400 |
| S5 | Burst from 1600 | 1600 (harmful adaptation) |
| S6 | Burst 1600-2400, then base | 2400 |
| S7 | Stable; tariffs rise to `[1.5, 2.5]` at 1600 | 2400 |

Generator G1 uses a deterministic rate schedule and costs of `±5`; generator G2 uses a random
burst start, continuous costs and autocorrelated tariffs. Development results use 100 streams
per cell; null calibration uses 2,000. The comparator in each cell is the strongest of the ten
incumbent allocator-engine pairs, chosen after the fact on the same block, which favours the
incumbents. Differences carry 95% paired-bootstrap intervals.

### 5.2 The failure is real and large

In the primary cell, onset-agnostic monitors detect almost nothing at small budgets while the
oracle detects almost everything (Table 1).

**Table 1.** Detection in S3 (benign burst from 1600, harm from 2400), started engine.

| Budget | Fixed | Paced | Evidence-directed | Exact growth | DE on-off | Oracle | Full feedback |
|---|---|---|---|---|---|---|---|
| 2% | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.62 | 0.99 |
| 5% | 0.00 | 0.08 | 0.07 | 0.06 | 0.07 | 0.97 | 0.99 |
| 10% | 0.00 | 0.47 | 0.43 | 0.07 | 0.41 | 1.00 | 0.99 |
| 20% | 0.84 | 0.93 | 0.96 | 0.84 | 0.99 | 1.00 | 0.99 |

At a 5% budget the fixed allocator exhausts the budget before onset on every stream: at its
rate of about 0.55, the burst from 1600 to 2400 alone costs about 185 dollars against a budget
of 160. The paced allocator survives, monitoring 89% of the horizon, but runs at a query rate
of 0.12 after onset. Full feedback spends about 816 dollars. The engine matters as much as the
allocator: with the plain engine, no allocator detects more than 0.01 in S3 below a 20%
budget, because 2,400 pre-onset events of negative drift bury the evidence.

### 5.3 Timing, not dilution

If dilution limited detection, evidence per post-onset dollar would rise with the post-onset
query rate. It does not (Table 2).

**Table 2.** Post-onset log-evidence per post-onset label dollar, S3, 5% budget.

| Allocator | Post-onset dollars per stream | Post-onset query rate | Stake 0.05 | Stake 0.2 |
|---|---|---|---|---|
| Paced | 22.8 | 0.12 | 0.0156 | 0.0481 |
| Evidence-directed | 20.8 | 0.26 | 0.0176 | 0.0561 |
| Reserve-only | 32.0 | 0.57 | 0.0176 | 0.0567 |
| Oracle | 153.9 | 0.48 | 0.0165 | 0.0518 |

At a 10% budget the same ratio spans 0.0160 to 0.0171 at stake 0.05 for post-onset rates from
0.24 to 0.99. The paced allocator's rate of 0.12 costs about 15% per dollar at stake 0.2,
a second-order effect. The first-order effect is the amount of money left: the oracle has
nearly seven times as many post-onset dollars as the paced allocator, and that difference
alone separates 0.08 detection from 0.97.

### 5.4 Can a reserve recover the gap?

A reserve is the direct remedy for timing: hold money back so that some remains when harm
starts. In the primary cell it works (Table 3).

**Table 3.** S3 at a 5% budget, against the strongest incumbent (paced, started, 0.08).

| Configuration | Detection | Difference [95% CI] | Restricted delay |
|---|---|---|---|
| RAEA `beta = 0.4`, `kappa = 0.5` | 0.24 | +0.16 [+0.06, +0.26] | -7% |
| RAEA `beta = 0.4`, `kappa = 0.25` | 0.20 | +0.12 [+0.03, +0.22] | -9% |
| Reserve-only (`beta = 0.3`) | 0.20 | +0.12 [+0.03, +0.22] | -9% |
| RAEA `beta = 0.3`, `kappa = 0.5` | 0.13 | +0.05 [-0.03, +0.14] | -1% |
| Time-only release | 0.13 | +0.05 [-0.03, +0.14] | -1% |
| RAEA `beta = 0.2`, `kappa = 0.25` | 0.06 | -0.02 [-0.09, +0.05] | +1% |
| No reserve | 0.00 | -0.08 [-0.14, -0.03] | +4% |

The gain tracks the reserve: it grows with `beta`, reserve-only alone recovers 12 points, and
without the reserve RAEA exhausts like the fixed allocator. An analytic pre-screen made the
same prediction before the grid was run: predicted post-onset log-growth rose from 1.42 for
paced to 2.15 for the largest reserve, with the reserve carrying the entire gain. Even the best
configuration closes only 18% of the gap to the oracle.

### 5.5 The reserve is a bet on when harm starts

A reserve held for late harm is unavailable for early harm. When harm starts at the beginning
of the burst (S5), the reserve is locked while the active budget drains, and reserve-only loses
16, 34 and 12 points at 2%, 5% and 10% budgets (Table 4). When harm starts early in a stable
regime (S1), the reserve costs at most 7 points, but every configuration with the
information-maximising step loses up to 46: at the base disagreement rate, predicted growth at
the posterior-mean stake is negative, so the step chooses a small rate and spends 67 of 320
dollars while detecting 0.01.

**Table 4.** Detection against the strongest incumbent outside the primary cell, started engine.

| Cell | Budget | Strongest incumbent | RAEA (`0.4`, `0.5`) | No reserve | Reserve-only |
|---|---|---|---|---|---|
| S1 (onset 800) | 5% | 0.25 | 0.01 | 0.01 | 0.18 |
| S1 | 10% | 0.47 | 0.01 | 0.01 | 0.45 |
| S1 | 20% | 0.47 | 0.01 | 0.01 | 0.47 |
| S5 (onset 1600 in burst) | 2% | 0.27 | 0.12 | 0.11 | 0.11 |
| S5 | 5% | 0.79 | 0.69 | 0.68 | 0.45 |
| S5 | 10% | 1.00 | 0.99 | 1.00 | 0.88 |

The primary cell's onset at 2400 coincides with the 75% release point. To test whether the gain
depends on that coincidence, we registered, before opening the development grid, onsets at
62.5% and 87.5% of the horizon and a second generator with the onset uniform on 55% to 95% of the
horizon (Table 5).

**Table 5.** Misaligned onsets, 12 cells (3 onset regimes by 4 budgets).

| Configuration | Worse | Better | Tied | Largest loss | Largest gain |
|---|---|---|---|---|---|
| RAEA (`0.4`, `0.5`) | 8 | 3 | 1 | -0.27 | +0.07 |
| Reserve-only | 8 | 3 | 1 | -0.54 | +0.05 |
| No reserve | 9 | 0 | 3 | -0.39 | 0.00 |

The gains are small and confined to the latest onset, after the last release. When the onset
falls between releases, the reserve has not yet opened and the active budget is gone; reserve-only
loses 54 points at a 10% budget with the onset at 62.5% of the horizon. No configuration meets
the pre-registered requirement of a primary gain with at most 3 points of loss in the other
cells, and none dominates the incumbents across onset regimes.

### 5.6 Null calibration

Every monitor must keep its false-alarm guarantee whatever its allocation. We ran 2,000 streams
in each of four boundary-null cells (stationary, benign burst, tariff change, burst with a
variance change) at budgets of 5% and 20%, for all twenty allocator-engine configurations. With
a Bonferroni correction over the eight cells, every exact one-sided upper bound on the
false-alarm rate is at most 5%; the worst is 4.26%, for the evidence-directed allocator with the
plain engine in the benign-burst cell at a 20% budget. The binding cell for almost every monitor
is the benign burst at the larger budget, where more boundary-null events are labelled. The
growth-based RAEA configurations raise fewer false alarms outside the burst (6 to 23 per 2,000
streams in the stationary cell, against 33 to 59 for the incumbents), because they query little
at the base rate; this is the same behaviour that costs them detection in S1, not additional
calibration.

### 5.7 Real electricity-reserve decisions

We replayed all monitors on paired reserve-procurement decisions built from hourly demand data
published by the U.S. Energy Information Administration for two balancing authorities, CISO and
ERCO. The deployed policy procures reserve when a frozen demand forecast exceeds a fixed
threshold; the reference policy uses a forecast refitted weekly. A positive paired cost means
the frozen policy's decision cost more. Each monitor was seeded with the authority's 2024
decisions and run on 2025 and on 2026 through 19 October, with 200 query-coin replicates per
path and unit tariffs. The data are a snapshot retrieved on 14 December 2026.

**Table 6.** Real paths.

| Path | Events | Disagreements | Mean paired cost on disagreements |
|---|---|---|---|
| CISO 2025 | 8,640 | 3 | -1.0 |
| CISO 2026 | 6,954 | 150 | +4.5 |
| ERCO 2025 | 8,664 | 1 | +5.0 |
| ERCO 2026 | 6,810 | 7 | +0.7 |

Disagreements occur in 0.01% to 2.2% of hours, so even a 5% budget pays for labelling every one;
the fixed allocator labels all of them at both budgets. Only CISO 2026 carries a strong harm
signal. On it, every started incumbent and full feedback alarm on all 200 replicates at both
budgets, and every plain-engine monitor never alarms. RAEA does not alarm with either engine. It
spends 8 to 13 dollars of a budget above 300: its 2024 seed year has 13 disagreements with a mean
paired cost of -2.2, so predicted growth starts negative and the rate stays low. We infer this
mechanism from spend; the query path was not recorded.

## 6. Discussion

**What limits budgeted monitoring.** The received picture of a budgeted monitor balancing
exhaustion against dilution is not what our measurements show. Evidence per dollar is a property
of the stake and the alternative, nearly flat in the query rate; detection is decided by whether
dollars remain when harm begins. This reframes the design question. An allocator that does not
know the onset can only move spending earlier or later, and every movement that helps one onset
regime hurts another, as the S3, S5 and misaligned-onset results show for reserves and the S1
results show for information-maximising rate choice.

**The value of onset information.** The oracle's advantage of up to about 89 detection points is
the value of knowing the onset exactly. It is an upper limit. A deployment calendar, a scheduled
model update or a forecast of regime change would supply partial onset information to which the
monitor is entitled, and a reserve released on such information, rather than on the calendar,
would turn the timing bet of Section 5.5 into an informed one. How much of the gap a realistic
prior recovers is the natural next question; our results show that without one, redistribution
gives no uniform improvement.

**Why a regret guarantee is hard.** Bandits-with-knapsacks analyses [15, 16] assume that the
reward of spending is observed. Here the reward is evidence, whose value depends on an unobserved
onset, and an allocator that spends nothing until it sees evidence can never see any. A guarantee
against the onset-aware reference therefore needs either a prior on the onset or explicit
exploration spending, which is what a reserve encodes heuristically. We do not prove a rate.

**Engines before allocators.** With the plain engine, no allocator detects late harm in the
primary cell below a 20% budget, and on real data the plain-engine monitors miss the one strong
signal that the started engine catches on every replicate. Restarting evidence over time matters
more for late harm than any allocation rule we tested.

**Information-maximising rate choice can starve itself.** Planning at the posterior-mean stake
under a weak alternative predicts negative growth at the base rate, so the planner queries almost
nothing. This failure appeared in simulation (S1) and on real data (CISO 2026), and it affects any
growth-maximising query rule used where the per-event excess under the alternative is small.

## 7. Limitations

The benchmark uses two simulated generators and one registered harm intensity; at that intensity
some cells (S2, S6, S7) are near the detection floor for every monitor, including the oracle, and
test non-degradation only. The allocator results come from the development block of 100 streams
per cell; the reserved confirmation blocks were not opened, because the registered development
gate failed. The real-data replay uses a snapshot retrieved after the registered one and may
reflect revisions to the published series; on it the budget never binds, so it tests validity
and sensitivity rather than allocation. Theorems 1 and 2 are standard; the performance of
allocation against an onset-aware reference is characterised empirically, not proved.

## 8. Conclusion

We set out to allocate a hard label budget over time so that an anytime-valid harm monitor would
neither run dry before late harm nor dilute its evidence. Dilution turned out to be a
second-order effect: evidence per dollar is nearly flat in the query rate, and detection is
decided by the dollars left at onset. A pre-registered reserve allocator recovers 16 points in the
cell it was designed for, but ablations and misaligned onsets show that the reserve is a bet on
onset timing that loses elsewhere. Validity holds throughout, provided labels are never priced
at the current tariff. The lever for budgeted monitoring is information about when harm starts,
and restarting evidence over time, not cleverer spending within the horizon.

## Reproducibility

Code, the frozen charter with dated amendments, seed registry and per-stream outputs are in the
`paper3-pathwise-harm-budget` branch: `src/shiftlab/dive/pathwise_budget.py` (monitors and
allocators), `scripts/run_pathwise_budget_grid.py` (stages `wp1`, `wp4`, `misaligned`, `null`),
`scripts/analyze_pathwise_budget.py`, `scripts/analyze_pathwise_null.py`,
`scripts/check_pathwise_dilution.py`, `scripts/build_eia_paired_reserve_snapshot.py` and
`scripts/run_pathwise_budget_eia.py`. Tests cover agreement with the registered monitors, zero
overspend under adversarial tariffs, no lookahead and the support bound. All experiments run on a
CPU.

## References

[1] Waudby-Smith and Ramdas. Estimating means of bounded random variables by betting. *Journal
of the Royal Statistical Society Series B*, 2024. arXiv:2010.09686.

[2] Podkopaev and Ramdas. Tracking the risk of a deployed model and detecting harmful
distribution shifts. *ICLR*, 2022. arXiv:2110.06177.

[3] Xu, Karampatziakis and Mineiro. Active, anytime-valid risk controlling prediction sets.
*NeurIPS*, 2024. arXiv:2406.10490.

[4] Waudby-Smith, Wu, Ramdas, Karampatziakis and Mineiro. Anytime-valid off-policy inference
for contextual bandits. *ACM/IMS Journal of Data Science*. arXiv:2210.10768.

[5] Zrnic and Candès. Active statistical inference. *ICML*, 2024. arXiv:2403.03208.

[6] Li et al. Active sequential two-sample testing. arXiv:2301.12616.

[7] Banerjee and Veeravalli. Data-efficient quickest change detection with on-off observation
control. *Sequential Analysis*, 2012. arXiv:1105.1361.

[8] Banerjee and Veeravalli. Data-efficient quickest change detection in minimax settings.
*IEEE Transactions on Information Theory*, 2013. arXiv:1211.3729.

[9] Lau and Tay. Asymptotically optimal sampling policy for quickest change detection with
observation-switching cost. arXiv:1912.11693.

[10] Gopalan, Lakshminarayanan and Saligrama. Bandit quickest changepoint detection. *NeurIPS*,
2021. arXiv:2107.10492.

[11] Fellouris and Veeravalli. Quickest change detection with controlled sensing. *IEEE Journal
on Selected Areas in Information Theory*, 2024. arXiv:2310.17223.

[12] Naghshvar and Javidi. Active sequential hypothesis testing. *Annals of Statistics*, 41(6),
2013.

[13] Chugg, Cortes-Gomez, Wilder and Ramdas. Auditing fairness by betting. *NeurIPS*, 2023.
arXiv:2305.17570.

[14] Timans, Verma, Nalisnick and Naesseth. On continuous monitoring of risk violations under
unknown shift. *UAI*, 2025. arXiv:2506.16416.

[15] Badanidiyuru, Kleinberg and Slivkins. Bandits with knapsacks. *FOCS*, 2013; *Journal of the
ACM*, 2018. arXiv:1305.2545.

[16] Liu, Jiang and Li. Non-stationary bandits with knapsacks. *NeurIPS*, 2022. arXiv:2205.12427.

[17] Balseiro, Lu and Mirrokni. Dual mirror descent for online allocation problems. *ICML*, 2020.
arXiv:2002.10421.

[18] Balseiro, Lu and Mirrokni. The best of many worlds: dual mirror descent for online
allocation problems. *Operations Research*. arXiv:2011.10124.

[19] Mahdavi, Jin and Yang. Trading regret for efficiency: online convex optimization with long
term constraints. *Journal of Machine Learning Research*, 13, 2012.
