# WP2 theory note: validity, pathwise feasibility, and what is not proved

Notation follows [the charter](charter.md), Sections 2-3. `F_{t-1}` is the information before
event `t`. `U_t` is the query coin, uniform on `[0,1)` and independent of `(A_t, D_t)` and of
`F_{t-1}`.

## T1. Anytime validity under predictable allocation

**Assumptions.** (i) `|D_t| <= M` and `D_t = 0` when `A_t = 0`. (ii) The query probability
`q_t in (0, 1]`, the bet indicator `beta_t in {0, 1}` (0 when the guard skips or stops) and the
bound `B_t = M / q_t + eps` are `F_{t-1}`-measurable. (iii) `Q_t = A_t 1{U_t < q_t}`.

**Claim.** Under `H0: E[D_t | F_{t-1}] <= eps`, for every fixed stake `lambda in [0, 1]`,
`W_t = prod_{s <= t} (1 + beta_s lambda Z_s / B_s)` with `Z_s = -eps + Q_s D_s / q_s` is a
nonnegative supermartingale with `W_0 = 1`. Fixed mixtures over stakes, and fixed mixtures over
prespecified start times, are as well. By Ville's inequality,
`P(sup_t E_t >= 1/alpha) <= alpha`, and this holds at any stopping time, including stopping
because the budget is exhausted.

**Proof.** Conditioning on `F_{t-1}` and on `(A_t, D_t)`, `E[Q_t | ...] = A_t q_t`, so
`E[Q_t D_t / q_t | F_{t-1}] = E[A_t D_t | F_{t-1}] = E[D_t | F_{t-1}]` by (i). Hence
`E[Z_t | F_{t-1}] = E[D_t | F_{t-1}] - eps <= 0`. Also `|Z_t| <= M / q_t + eps = B_t`, so the
factor is in `[1 - lambda, 1 + lambda]`, which is nonnegative. Because `beta_t` and `B_t` are
`F_{t-1}`-measurable, `E[1 + beta_t lambda Z_t / B_t | F_{t-1}] = 1 + beta_t lambda
E[Z_t | F_{t-1}] / B_t <= 1`. Convex combinations with weights fixed in advance preserve the
supermartingale property, and a component that is constant before its start time is still a
supermartingale. QED.

This is the standard predictable-IPW betting argument (Xu, Karampatziakis & Mineiro 2024;
Waudby-Smith et al. 2024). It is not a contribution. What matters for Paper 3 is what breaks it.

**Remark 1 (the current tariff or disagreement flag must not set `q_t`).** Suppose `q_t`
depends on `A_t`, with bounds `B^0` on agreements and `B^1` on disagreements. Then
`E[Z_t / B_t | F] = -eps P(A=0) / B^0 + (E[A D] - eps P(A=1)) / B^1`. At the boundary
`E[A D] = eps`, this equals `eps P(A=0) (1/B^1 - 1/B^0)`, which is positive whenever
`B^1 < B^0`. The same argument applies to `q_t = q(C_t)` when the cost on disagreements
correlates with the tariff. A rule of the form "maximise growth minus `lambda C_t q`", using
the *current* tariff, is therefore not valid under the population null. It needs the stronger
null `E[D_t | F_{t-1}, C_t] <= eps`. The charter forbids it, and RAEA prices with the
validation mean tariff `c_bar` and the past rate estimate `r_hat_t`. The no-lookahead tests
check that `q_t` does not change when `A_t`, `C_t` or `D_t` change.

**Remark 2 (skipping is free; dropping a bet in hindsight is not).** A skip decided from
`F_{t-1}` contributes the factor 1 and keeps validity. A skip decided after seeing `C_t`
(for example "skip if this label is too expensive") is the selection in Remark 1.

## T2. Pathwise budget feasibility

**Claim.** If a query at `t` is possible only when `B - S_{t-1} >= C_max` (and, for RAEA,
`B_avail,t - S_{t-1} >= C_max` with `B_avail,t <= B`), then `S_T = sum_t C_t Q_t <= B`
surely.

**Proof.** Induction: `S_0 = 0 <= B`. If `Q_t = 0`, then `S_t = S_{t-1}`. If `Q_t = 1`, the
guard held, so `S_t = S_{t-1} + C_t <= S_{t-1} + C_max <= B`. QED.

The guard wastes at most `C_max` of the budget. It is predictable, so by Remark 2 it does not
affect T1. Again, this is not a contribution.

## T3. Performance against a feasible reference schedule: status

**Reference problem.** With the disagreement schedule `r_t` and onset `tau` known, the best
deterministic schedule solves
`max_{q_tau..q_T} sum_{t >= tau} g_t(q_t)` subject to `c_bar sum_t r_t q_t <= B`, where
`g_t(q) = (1 - r_t q) log(1 - eta eps / B(q)) + r_t q E log(1 + eta (D/q - eps) / B(q))` is the
one-step growth (implemented as `growth_per_event`). Spending nothing before `tau` is optimal
for the reference, because pre-onset bets only lose wealth under `E[D_t] <= 0`. The `oracle` arm
is a feasible, simple version of this schedule (constant `q` after onset).

**Two facts the experiments measure, without a general theorem.**
- *Exhaustion.* A constant `q` spends about `c_bar q sum_{t < tau} r_t` before onset. In S3 at
  `b = 0.05`, `q_fixed ~ 0.55`, and the burst from 1600 to 2400 alone costs about
  `0.42 * 0.55 * 800 ~ 185 > B = 160`. So fixed allocation is expected to exhaust before onset.
- *Dilution.* At small stakes, and when the alternative's per-event excess `r_t mu - eps` is
  positive, `g_t(q)` with bound `M/q + eps` increases in `q` over the grid. A paced
  `q = b / r_burst ~ 0.12` then earns much less per post-onset event than the oracle's `q`.
  If the excess is negative, or the stake is large, `g_t` decreases in `q`, and a
  growth-maximiser stops spending. This is why the frozen alternative had to be amended
  (charter A1). `growth_per_event` makes both cases checkable.

**What is not proved.** A dynamic-regret bound for RAEA against the reference schedule with an
unknown onset. The obstacle is specific: the reward of spending (evidence) is not observed and
depends on whether harm has started, so the bandits-with-knapsacks analyses (Badanidiyuru et
al. 2013; Liu, Jiang & Li 2022) do not apply as they stand. Any allocation that spends nothing
until it has evidence cannot get evidence, so a guarantee needs either a prior on `tau` or
exploration spending, which is what the reserve and the time-release schedule encode
heuristically. I do not promise a rate.

## Consequence under the charter's WP2 rule

Only T1 and T2 are established, and both are standard. Per the charter they are not presented
as the algorithmic result. The literature audit shows that RAEA's components are credited to
earlier work. The algorithm track continues to WP3/WP4 only as an empirical question: does
this combination beat the incumbents in this setting? Remark 1 is a useful, checkable caution
for this setting: price with the current tariff and validity is lost. It is worth reporting,
but it is a caveat, not a method.
