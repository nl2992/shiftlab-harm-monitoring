# Paper 3 manuscript outline (skeleton, not drafted)

The algorithm track stopped at WP4, so a method paper claiming a burst-robust allocator is not
supported. This outline is for the paper the evidence does support: a short negative-result and
diagnosis paper. Every claim cites the record it rests on; claims marked *(descriptive)* need a
WP5 or WP6 run with `--descriptive` and cannot change the WP4 verdict.

**Working title.** When to spend a label budget: exhaustion is a timing problem for budgeted
anytime-valid harm monitors.

**Paper type.** New problem setting with a negative method result.

## 1. Introduction
- Setting: a gated Horvitz-Thompson betting e-process monitors paired decision harm under a
  hard dollar cap with varying disagreement rates and tariffs. Source: `charter.md` Sections 1-3.
- Failure mode: fixed-rate gating spends the budget on benign bursts before late harm. Source:
  `wp1_results.md` (S3 at 5%: exhausted before onset on 100% of streams; oracle 0.97 against 0.08).
- Contribution 1: the operative failure is the timing of spend, not dilution of the support bound
  (`wp4_results.md`, dilution check; `scripts/check_pathwise_dilution.py`).
- Contribution 2: a reserve is a prior on onset time; registered ablations and misaligned onsets
  show the gain is the schedule matching the onset (`wp4_results.md`).
- Contribution 3: a validity remark: pricing labels at the current tariff or flag breaks the
  false-alarm guarantee (`theory.md`, Remark 1).

## 2. Related work
Source: `literature_audit.md` (RQ1-RQ4, verified citations). Controlled sensing and DE-CuSum
(observation control), active anytime-valid inference (adaptive query probabilities), budget
pacing and bandits with knapsacks (dual prices), and the absence of work on the `q`-dependent
support bound.

## 3. Problem and monitor
Null `E[D_t | F_{t-1}] <= eps`; increment `-eps + Q_t D_t / q_t`; predictable bound
`M / q_t + eps`; pathwise guard `B - S_{t-1} >= C_max`. Theorems T1 (validity) and T2 (pathwise
feasibility) with standard proofs (`theory.md`). Remark 1 with its counterexample.

## 4. Allocation rules
Fixed, paced, evidence-directed, exact-growth, DE-style on-off, RAEA and its three ablations;
plain and started engines. Source: `src/shiftlab/dive/pathwise_budget.py`, charter Section 5.

## 5. Experiments
- 5.1 Generators and scenarios (G1 S1-S7, G2, misaligned onsets). Table: scenario definitions.
- 5.2 WP1 failure modes. Table from `outputs/pathwise_budget/wp1_dev/summary.csv`.
- 5.3 WP4 grid and the non-degradation failure. Table: S3 gain against S1/S5 losses, from
  `wp4_dev/comparisons.csv`.
- 5.4 Attribution by ablation (reserve-only, no-reserve, time-only).
- 5.5 Misaligned onsets: 12 cells, worse in 8. From `misaligned_dev` and `misaligned_g2dev`.
- 5.6 Dilution check: evidence per post-onset dollar against post-onset `q`; post-onset dollars
  (paced 23, oracle 154).
- 5.7 *(descriptive)* Null calibration: all 20 arms pass at 2,000 streams per cell, worst bound
  4.26% (`wp5_wp6_descriptive.md`).
- 5.8 *(descriptive)* EIA paths: the budget never binds; RAEA misses the one alarming path
  (`wp5_wp6_descriptive.md`).

## 6. Discussion
Value of onset knowledge (oracle gap is an upper limit, not what a hazard prior recovers);
what a hazard-informed reserve would need; why criterion 3 is inert (charter A3.4).

## 7. Limitations
Simulated generators; one registered harm mean; T3 unproved; confirmation seeds unopened because
the gate failed.

## Figures
1. Spend trajectories in S3 at 5%: fixed, paced, reserve-only, oracle (dollars over time with
   the onset marked).
2. Detection difference against the strongest incumbent across scenarios (S3 gain, S1/S5 losses).
3. Misaligned-onset detection by onset position relative to the release edges.
4. Evidence per post-onset dollar against post-onset `q`.
