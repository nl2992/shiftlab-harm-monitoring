# WP4 results: development grid, misaligned onsets, dilution check

Runs (all on development seeds, nothing on confirmation seeds):
- `run_pathwise_budget_grid.py --block dev --stage wp4`: G1, 65,100,000-65,100,099, every
  incumbent with both engines (A1 alternative), RAEA grid `beta x kappa`, three ablations.
- `--stage misaligned` on `dev` (G1 `S3_early`, `S3_late`) and `g2dev` (G2 `S3_wide`,
  65,150,000-65,150,099), registered in A3 before WP4 was opened.
- `scripts/check_pathwise_dilution.py` (A3.5).

Comparator: the strongest incumbent arm-engine pair in each cell, chosen on the same block.
Started-engine rows are shown, since the plain engine cannot detect late harm for any arm.

## 1. Primary cell (S3, `b = 0.05`)

| Configuration | Detection | Difference vs strongest (paced, started, 0.08) [95% paired bootstrap] | Restricted delay change |
|---|---|---|---|
| `raea_b40_k50` | 0.24 | +0.16 [+0.06, +0.26] | -7% |
| `raea_b40_k25` | 0.20 | +0.12 [+0.03, +0.22] | -9% |
| `raea_reserveonly` (`beta` 0.3) | 0.20 | +0.12 [+0.03, +0.22] | -9% |
| `raea_b30_k50` | 0.13 | +0.05 [-0.03, +0.14] | -1% |
| `raea_timeonly` | 0.13 | +0.05 [-0.03, +0.14] | -1% |
| `raea_b20_k25` | 0.06 | -0.02 [-0.09, +0.05] | +1% |
| `raea_noreserve` | 0.00 | -0.08 [-0.14, -0.03] | +4% |

Three configurations meet primary criterion 1 (+8 points). The oracle reaches 0.97, so even the
best configuration closes only 18% of the gap.

## 2. Non-degradation (fails for every configuration)

Detection against the strongest incumbent in each cell (started engine):

| Cell | `b` | Strongest incumbent | `raea_b40_k50` | `raea_noreserve` (growth and price, no reserve) | `raea_reserveonly` (reserve, fixed `q`) |
|---|---|---|---|---|---|
| S1 (onset 800) | 0.05 | 0.25 | 0.01 | 0.01 | 0.18 |
| S1 | 0.10 | 0.47 | 0.01 | 0.01 | 0.45 |
| S1 | 0.20 | 0.47 | 0.01 | 0.01 | 0.47 |
| S5 (harmful adaptation at 1600) | 0.02 | 0.27 | 0.12 | 0.11 | 0.11 |
| S5 | 0.05 | 0.79 | 0.69 | 0.68 | 0.45 |
| S5 | 0.10 | 1.00 | 0.99 | 1.00 | 0.88 |

Worst non-degradation difference across S1, S2, S5 and S7: -0.46 for every configuration with
the growth step, and -0.34 for reserve-only. **No configuration passes the WP4 gate.**

The ablations separate two causes:
- **Growth step (every configuration that has it, with or without a reserve).** At the base
  rate, predicted growth under the alternative is negative at the posterior-mean stake (about
  0.31 early on). The argmax therefore picks a small `q`. In S1 at 10% RAEA spends 67 of 320
  dollars and detects 0.01; `raea_noreserve` does the same. This is the
  `ExactMixtureGrowthQueryPolicy` convention (plan at the posterior-mean stake), carried into a
  regime where small stakes would still win. It accounts for the S1 losses.
- **Reserve (reserve-only isolates it).** It costs little in S1 (0 to -7 points), where the
  active budget covers an early onset. It costs a lot when harm starts after the active budget
  has drained but before the release: S5 -16 / -34 / -12 at 2 / 5 / 10%.

**The verdict does not depend on the growth defect.** Reserve-only has no growth step and still
fails non-degradation (S5 at 5%: 0.45 against 0.79). Fixing the growth step would not rescue the
gate.

## 3. Misaligned onsets (A3.2), all 12 cells

| Cell | `b` | Strongest incumbent | `raea_b40_k50` | Reserve-only | No reserve | Oracle |
|---|---|---|---|---|---|---|
| G1 `S3_early` (onset 0.625 T) | 0.02 | 0.09 | 0.05 | 0.03 | 0.00 | 0.59 |
| | 0.05 | 0.41 | 0.24 | 0.20 | 0.02 | 0.96 |
| | 0.10 | 0.92 | 0.70 | 0.38 | 0.67 | 1.00 |
| | 0.20 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 |
| G1 `S3_late` (onset 0.875 T) | 0.02 | 0.00 | 0.01 | 0.00 | 0.00 | 0.64 |
| | 0.05 | 0.00 | 0.07 | 0.05 | 0.00 | 0.98 |
| | 0.10 | 0.12 | 0.14 | 0.14 | 0.00 | 0.99 |
| | 0.20 | 0.68 | 0.58 | 0.34 | 0.45 | 0.99 |
| G2 `S3_wide` (onset U[0.55 T, 0.95 T)) | 0.02 | 0.16 | 0.01 | 0.03 | 0.00 | 0.72 |
| | 0.05 | 0.33 | 0.10 | 0.12 | 0.02 | 0.76 |
| | 0.10 | 0.48 | 0.21 | 0.40 | 0.27 | 0.76 |
| | 0.20 | 0.56 | 0.40 | 0.59 | 0.41 | 0.76 |

| Configuration | Worse | Better | Tied | Largest loss | Largest gain |
|---|---|---|---|---|---|
| `raea_b40_k50` | 8 | 3 | 1 | -0.27 (`S3_wide`, 10%) | +0.07 |
| Reserve-only | 8 | 3 | 1 | -0.54 (`S3_early`, 10%) | +0.05 |
| No reserve | 9 | 0 | 3 | -0.39 | 0.00 |

The only gains are small and confined to `S3_late` (onset after the last release) and one
`S3_wide` cell. The S3 gain came largely from the 0.75 T release edge coinciding with the
onset at 2400. **No "burst-robust" claim is supported.**

## 4. Dilution check (A3.5)

Post-onset log-evidence per post-onset label dollar, S3, plain engine, `b = 0.05`:

| Arm | Post-onset dollars per stream | Post-onset `q` | Stake 0.05 | Stake 0.2 |
|---|---|---|---|---|
| paced | 22.8 | 0.12 | 0.0156 | 0.0481 |
| evidence-directed | 20.8 | 0.26 | 0.0176 | 0.0561 |
| reserve-only | 32.0 | 0.57 | 0.0176 | 0.0567 |
| oracle | 153.9 | 0.48 | 0.0165 | 0.0518 |

At 10% the same ratios span 0.0160-0.0171 (stake 0.05) for `q` between 0.24 and 0.99.
Evidence per dollar is nearly independent of `q`; paced at `q = 0.12` loses about 15% per
dollar at stake 0.2. Arms differ almost entirely in **how many dollars remain after onset**
(23 against 154). The operative failure is the timing of spend, not inflation of the `1/q`
bound. The exhaustion-versus-dilution framing from the plan does not hold here: dilution is a
second-order effect.

## 5. Decision

Charter Section 8, WP4: no configuration meets a primary criterion together with the
non-degradation rule. The plan's decision tree asks next whether there is a useful Pareto
improvement. There is not: every configuration that gains in S3 loses more elsewhere (S5,
`S3_early`, `S3_wide`), and for reserve-only that holds without the growth defect. **The RAEA algorithm track stops at WP4.** WP5 (null calibration
and confirmation) is not run for RAEA, and the confirmation seed blocks remain unopened.
