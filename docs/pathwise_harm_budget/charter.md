# Paper 3 charter: allocating a pathwise label-dollar budget over time

**Status.** Frozen 2026-12-13 before any allocation arm was compared. Base commit
`ffdbe5d` (head of `paper1-reproducibility-and-wording`, PR #1, used explicitly as the
dependency; PR #1 is not merged). Branch `paper3-pathwise-harm-budget`.
Idea evaluation: [idea_evaluation.md](idea_evaluation.md) (Accept with Revisions).

Amendments must be appended in Section 11 with a date and the reason, before the results they
affect are opened.

## 1. Question

Given a finite horizon, a hard label-dollar budget, and an unknown time-varying disagreement
process, how should labels be allocated over time to detect harmful decision deterioration?
The source is ledger mechanism M8 ([exit ledger](../algorithm_search_exit_ledger.md)):
fixed-rate gating exhausts the budget before late harm; past-paced gating lowers `q` during
bursts and inflates the support bound `5/q`.

## 2. Model and estimand

Events `t = 1..T`, `T = 3200`, preceded by `V = 400` validation events (base rate, no harm).
`A_t` disagreement indicator, `D_t` paired cost difference with `|D_t| <= M = 5` and
`D_t = 0` when `A_t = 0`, `C_t` label tariff in `[0.5, 2.5]`, `Q_t` query indicator, `q_t`
query probability.

- Null: `H0: E[D_t | F_{t-1}] <= eps`, `eps = 0.1`, `alpha = 0.05`.
- Increment (no proxy, Horvitz-Thompson): `Z_t = -eps + Q_t D_t / q_t`.
- Predictable support bound: `B_t = M / q_t + eps`.
- E-process: fixed mixture over stakes `{0.05, 0.1, 0.2, 0.4, 0.8}` of
  `prod (1 + lambda Z_s / B_s)` (the registered `PredictableBoundMeanEProcess`), or its
  started mixture over starts `{0, 400, ..., 2800}` (the registered started engine).
- Budget: `B = b * mean(validation tariffs) * T` for budget rate `b`, the convention of
  `replay_gated`. Constraint: `sum_t C_t Q_t <= B` almost surely.

## 3. Information rule (filtration)

`F_{t-1}` holds validation data, and for `s < t`: `A_s`, `C_s`, `Q_s`, and `D_s` when queried.
The rate schedule's public part is only the horizon `T` and calendar position `t/T`.

`q_t`, `B_t`, the stake posterior, reserve releases, the dual price and the budget guard are
`F_{t-1}`-measurable. **They may not read `A_t` or `C_t`.** Reason: with a bound chosen after
seeing a current covariate, `E[Z_t | F_{t-1}] <= 0` does not imply
`E[Z_t / B_t | F_{t-1}] <= 0` (see `PredictableBoundMeanEProcess`). The guard therefore
skips or stops when remaining budget is below `C_max = 2.5`, not below the current tariff.
A skipped event contributes the factor 1.

## 4. Scenarios

Generator G1 (primary): deterministic rate schedule (`r = 0.09` base, `0.42` burst), costs
`+-5` with the required mean on disagreements, tariffs `0.5 + Beta(2,2)` i.i.d.

| Cell | Disagreement | Harm (mean of `D` on a disagreement = 2.0 after onset) |
|---|---|---|
| S1 | Stable | Onset 800 (early) |
| S2 | Stable | Onset 2400 (late) |
| **S3 (primary)** | Burst from 1600 to end | Onset 2400 |
| S4 | Burst from 1600 to end | None (balanced costs) |
| S5 | Burst from 1600 | Onset 1600 (harmful adaptation) |
| S6 | Burst 1600-2400, then base | Onset 2400 |
| S7 | Stable; tariffs move to `[1.5, 2.5]` at 1600 | Onset 2400 |

Null calibration cells (boundary null `E[D_t] = eps` on every event): N1 stationary,
N2 benign burst, N3 tariff change, N4 burst plus variance change (costs `+-5` become `+-1`
at 1600 with the same mean).

Generator G2 (second): random burst start in `[0.4T, 0.6T)` lasting at least to `0.7T`,
harm onset uniform in `[0.7T, 0.8T)` (S1: `[0.2T, 0.3T)`), continuous costs
`5 (2 Beta - 1)` with concentration 2, clipped AR(1) tariffs (`phi = 0.97`) independent of
costs. Cells S1, S2, S3, S4 and the boundary null N2.

**Harm intensity (pilot rule, applied on pilot seeds with the oracle arm only, no arm
comparison).** Smallest harm mean in `{1, 1.5, 2, 3, 4}` at which the oracle detects at least
90% at `b = 0.05` in S3. Pilot result (20 streams): harm mean 2.0 gives oracle detection 0.65 /
0.95 / 1.00 / 1.00 at `b` = 2/5/10/20% in S3. **Frozen: harm mean 2.0.** At this level S2 and
S6 are near the floor for every arm (oracle 0.10-0.15); they test non-degradation only. The
rule was written after a first pilot showed that a per-event excess parametrisation capped
harm at 0.35 and left even the oracle at 5% detection.

## 5. Arms

Every allocation rule runs with both engines (plain and started), on common streams, query
coins and guard.

| Arm | Role |
|---|---|
| `fixed` | Validation-matched constant `q` (`DisagreementPacer.fixed`) |
| `paced` | Registered 200-event past-only pacer, `q` clipped to `[0.10, 1]` |
| `evidence_directed` | Registered `EvidenceDirectedQueryPolicy` (activation 0, power 1), `q` in `[max(0.05, q_fixed/2), 1]` |
| `exact_growth` | Registered `ExactMixtureGrowthQueryPolicy` with the frozen alternative, dual fitted to `q_fixed` |
| `de_onoff` | DE-CuSum-style observation control: `q_fixed/2` (floor 0.05) while `log E <= 0`, else `min(1, 2 q_fixed)` |
| `raea` | Candidate (Section 6) |
| `oracle` | Knows onset and schedule; spends nothing before onset; informational only |
| `full_feedback__started` | Labels everything, no budget; reference only |

## 6. Candidate: reserve-aware evidence allocation (RAEA)

1. Reserve a fraction `beta` of `B`. Release `1/3, 2/3, 1` of it at progress `0.50, 0.75,
   0.90`. Early release: if `log E_{t-1} >= kappa log(1/alpha)`, the next tranche opens now.
   Released budget never re-locks.
2. Within the released budget choose `q` from `{0.05, 0.1, 0.2, 0.4, 0.8, 1}` maximising
   `g(q) - lambda_t * r_hat_t * c_bar * q`, where `g` is the exact one-step expected log growth
   of the gated bet with bound `5/q + eps` under the frozen alternative (mean 1.5 on a
   disagreement; amendment A1), at the posterior-mean stake, and `r_hat_t` is the past 200-event
   disagreement rate.
3. Dual price: `lambda_0` is the smallest price at which the validation choice is at most
   `q_fixed`; `lambda_{t+1} = [lambda_t + 10 lambda_0 (S_hat_t - B t/T) / B]_+` with the
   predictable compensator `S_hat_t = sum A_s q_s C_s`.
4. Guard: skip while released budget minus spend is below 2.5; stop for good when total
   budget minus spend is below 2.5.

Development grid (WP4) varies only `beta in {0.2, 0.3, 0.4}` and `kappa in {0.25, 0.5}`.
Ablations: time-only release (`kappa` off), no reserve (`beta = 0`), reserve-only (fixed `q`
inside the released budget).

The growth step reuses the exact two-point expectation rather than
`ExactMixtureGrowthQueryPolicy` itself, because that class assumes one global bound while
RAEA's bound depends on `q`. The class is used unchanged as the `exact_growth` incumbent.

## 7. Metrics

Detection probability at the horizon; restricted mean detection delay (non-detection counts as
`T - onset`); conditional median delay; labels; dollars; fraction of the horizon before
permanent exhaustion; cumulative excess harm `sum (E[D_t] - eps)_+` from onset to alarm or `T`;
false-alarm probability. Uncertainty: paired bootstrap over streams (2,000 resamples) for
differences; exact Clopper-Pearson bounds for rates.

## 8. Gates and success criteria

The strongest comparator in a cell is the incumbent arm-engine pair (`fixed`, `paced`,
`evidence_directed`, `exact_growth`, `de_onoff`, each with both engines) with the highest
detection on the **same block being evaluated**, chosen after the fact (conservative).

- **WP1.** Fixed is at least as good as paced in S5 (the registered ordering under harmful
  adaptation); fixed exhausts the budget before onset in S3 on most streams at `b <= 0.05`; the
  oracle beats the best incumbent by at least 10 points in S3 at some budget. If not, stop and
  reconcile the generator.
- **WP2.** Literature audit plus T1 and T2. If RAEA reduces to DE-CuSum or a known knapsack
  rule, narrow the claim.
- **WP3.** All validity, feasibility and no-lookahead tests pass.
- **WP4 (development, 100 streams per cell).** Proceed if some RAEA configuration meets any
  primary criterion below in S3 at `b = 0.05` on the development block, with no more than 3
  points degradation in S1, S2, S5 and S7.
- **WP5.** Null calibration: exact one-sided 95% upper bound on the false-alarm rate at most 5%
  in every null cell, 2,000 streams each. One debug cycle on a fresh block, then stop.
  Confirmation on fresh seeds with everything frozen.

Primary criteria (any one), RAEA against the strongest comparator, S3, `b = 0.05`:
1. Detection at least 8 points higher.
2. Restricted mean delay at least 15% lower, with detection at most 3 points worse.
3. Detection within 3 points while spending at least 10% fewer dollars.

Plus: at most 3 points degradation in stable or early-onset cells; replication on a fresh
block; replication on G2.

## 9. Seed registry (audited 2026-12-13)

The plan's proposed pilot block 64,000,000-64,000,019 is already used by
`scripts/precheck_second_generator.py`; 64M blocks belong to Paper 1 follow-ups. Paper 3
uses the 65M family, and every generator is seeded with `[PAPER3_TAG, generator, seed]`, so
streams cannot coincide with earlier papers' even where integers overlap.

| Block | Seeds |
|---|---|
| Smoke | 65,000,000-65,000,019 |
| Pilot (generator calibration only) | 65,010,000-65,010,019 |
| Development (G1) | 65,100,000-65,100,099 |
| Development (G2) | 65,150,000-65,150,099 |
| Null calibration | 65,200,000-65,201,999 |
| Null calibration rerun (one debug cycle only) | 65,250,000-65,251,999 |
| Primary confirmation (G1) | 65,300,000-65,300,299 |
| Second-generator confirmation (G2) | 65,400,000-65,400,299 |

Earlier blocks used in this repository: 20,373,024-20,373,083; 58,400,000-58,602,000;
61,000,000-62,000,099; 63,000,000-63,200,099; 64,000,000-64,300,099.

## 10. Compute

Replay is vectorised over streams on CPU. Generation is cheap; the Colab T4 notebook
(`notebooks/colab_t4.ipynb`) is available, but no stage is expected to need it.

## 11. Amendments

**A1 (2026-12-13, before any RAEA or `exact_growth` result was opened).** The frozen
alternative for growth-based allocation changes from mean 1.0 to **1.5** on a disagreement.
Reason: an analytic check of `growth_per_event` showed that mean 1.0 at the base rate gives a
per-event mean of 0.09, below `eps = 0.1`. It is then not an alternative, predicted growth is
negative for every `q`, and a growth-maximiser stops spending at base rate. Mean 1.5 gives
0.135 at base rate and 0.63 in a burst, which is an alternative in both regimes and still
conservative against the true harm mean 2.0. The WP1 incumbent run had already started with
1.0. Its `exact_growth` rows therefore use 1.0 and are superseded by the WP4 run, which repeats
every incumbent on the same development block.

**A2 (2026-12-13, after WP1, before any RAEA run).** Add the analytic pre-screen that the
plan places at the start of WP4. `scripts/run_pathwise_budget_prescreen.py` runs a mean-field
version of each allocation rule on the S3 schedule at `b = 0.05`: expected disagreements
`r_t`, tariff `c_bar = 1`, fixed stake `eta = 0.2`, evidence release off (it needs realised
evidence). The score is predicted post-onset log-growth, `sum_{t >= 2400} g_t(q_t)` under the
registered harm mean 2.0, over the events where budget remains. **Pass rule:** some
RAEA grid configuration scores at least 1.2 times the larger of fixed and paced. Otherwise,
simplify once (reserve-only) and rescore; if that also fails, stop the algorithm track.

**A3 (2026-12-13, WP4 grid running, no WP4 result opened).**
1. *Freeze rule.* Among RAEA configurations meeting the WP4 gate, freeze the one with the
   fewest components whose S3 detection at `b = 0.05` is within 3 points of the best
   configuration. Component counts: `raea_reserveonly` (reserve with time and evidence
   release, fixed `q`) 1; `raea_noreserve` (growth step and price) 2; `raea_timeonly`
   (reserve, growth, price) 3; grid configurations (reserve, evidence release, growth, price)
   4. Ties go to higher S3 detection, then smaller `beta`. If reserve-only is frozen, the growth
   step and price are not part of any claim.
2. *Misaligned-onset cells.* The release edges (0.50, 0.75, 0.90 T) and every G1 late onset
   (2400 = 0.75 T) coincide, so a win could reflect the schedule knowing when harm arrives.
   Added before opening WP4: `S3_early` (burst from 1600, onset 2000 = 0.625 T), `S3_late`
   (burst from 1600, onset 2800 = 0.875 T), and G2 `S3_wide` (onset uniform on
   `[0.55 T, 0.95 T)`). They run as stage `misaligned` on the development blocks, and the frozen
   configuration must also meet the non-degradation rule there (at most 3 points below the
   strongest incumbent). A failure there blocks any "burst-robust" claim.
3. *Simultaneous null bound.* The frozen arm passes null calibration if every per-cell
   Clopper-Pearson upper bound at level `1 - 0.05/8` (4 null cells by 2 budgets, Bonferroni) is
   at most 5%.
4. *Criterion 3 is inert.* Every budgeted arm spends down to the guard (about 157 of 160 dollars
   in WP1), so "same detection with 10% fewer dollars" cannot fire on total spend. It stays in
   the gate unchanged. Dollars spent up to the alarm are reported as a secondary metric.
5. *Dilution check.* Before the dilution framing is used, compare post-onset log-evidence gain
   per post-onset dollar across arms on the WP4 streams. At a fixed stake, `growth_per_event`
   is nearly linear in `q`, so growth per dollar may not depend on `q`, and exhaustion alone may
   be the operative failure.
