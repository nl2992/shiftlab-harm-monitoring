# Theorem 3 empirical check (validation seeds 71990000+1000*cell+k, 200 paths per cell; family A, strong harm, rho1 = 0.41)

Script `scripts/run_kdd_coverage.py`; per-cell table `kdd_coverage_check.csv`. 6 arms x onset {25, 50, 75}% x budget {5, 10, 20}% (54 cells). For each cell: mean labels bought before onset (E_0[S(tau)]), reserve R = N_max - E_0[S(tau)], and the Theorem 2/3 ceiling = largest power x with kl(x, 0.05) <= kappa R (kappa = 0.0185 nats/label for strong constant excess at rho = 0.41, e0 = eps), compared with the measured detection probability.

Results.
- The ceiling was never exceeded: 0 violations in 54 cells (criterion: measured detection <= ceiling + 2 SE). Consistent with the theorem; the check is a necessary-condition check and the ceiling is loose almost everywhere (it ignores the finite interval after late onsets, the composite null and the engine).
- The reserve term binds only at r = 5%: front-loaded and paced spend 91-97 of 120 labels before a 50/75% onset, giving ceilings 0.35-0.57, and both detect 0 of 200; fixed gating at 75% onset (92 labels spent, ceiling 0.39) detects 0/200.
- Ordering by labels spent before onset reproduces the coverage story: at r = 5%, 50% onset, detection falls as pre-onset spending rises: de_cusum 0.23 (5.8 labels), v2 0.025 (8.0), fixed reserve 0.025 (31), fixed gate / paced 0 (63), front-loaded 0 (96). Early-spending arms keep detection at 25% onset (they have budget left) and lose it at 75%.
- Late onsets are also hurt for a reason Theorem 3 does not capture: at 75% onset with ample reserve (r = 20%, reserve > 465 labels) pausing arms still detect only 0.16-0.25, versus 0.64-0.84 at 25-50% onset, because only 600 events remain after onset (Corollary 3b's opportunity term rho D). This is a horizon effect, not a budget effect.
- Reserve held back is necessary but not sufficient: fixed reserve at 20% budget detects 0.93 / 0.90 / 0.48 at the three onsets.
