# Phase 2 confirmatory results (seeds 83,000,000+, drain=True, SR engine, family A, 400 reps/cell)
rows 374400; budget violations (capped arms): 0

## H-A: V2 minus comparator, harmful burst, strong, delays 25/100/200, pooled over onsets (paired)

| budget | vs de | vs de_pa | vs v2_noburst |
|---|---|---|---|
| 10% | -0.006 [-0.021, +0.009] | +0.193 [+0.175, +0.210] | -0.005 [-0.012, +0.002] |
| 20% | -0.003 [-0.009, +0.003] | -0.104 [-0.119, -0.090] | +0.003 [-0.001, +0.007] |

Pooled (10% and 20%): V2-de -0.004 [-0.013, +0.004]; V2-de_pa +0.044 [+0.033, +0.056]. H-A NOT MET (needs both lower bounds > 0).

## H-B: delay 0 (same cells), V2 minus comparator (needs >= -0.05)

| budget | vs de | vs de_pa |
|---|---|---|
| 10% | +0.012 [-0.013, +0.037] | +0.012 [-0.014, +0.037] |
| 20% | -0.001 [-0.010, +0.008] | -0.001 [-0.010, +0.008] |

H-B MET (point estimates).

## H-C: benign-burst exhaustion, V2 minus comparator (hypothesis: negative; CI upper < 0)

| budget | delays | vs de | vs de_pa | vs fixed_reserve |
|---|---|---|---|---|
| 5% | [25, 100, 200] | -0.355 [-0.372, -0.337] | -0.520 [-0.537, -0.504] | -0.520 [-0.536, -0.503] |
| 5% | [0] | -0.107 [-0.138, -0.077] | -0.107 [-0.138, -0.077] | -0.779 [-0.802, -0.756] |
| 10% | [25, 100, 200] | -0.273 [-0.288, -0.258] | -0.804 [-0.817, -0.791] | -0.804 [-0.818, -0.792] |
| 10% | [0] | -0.068 [-0.087, -0.052] | -0.068 [-0.087, -0.051] | -0.937 [-0.950, -0.922] |
| 20% | [25, 100, 200] | -0.024 [-0.030, -0.018] | -0.654 [-0.669, -0.639] | -0.561 [-0.578, -0.546] |
| 20% | [0] | -0.007 [-0.014, -0.001] | -0.007 [-0.014, -0.001] | -0.568 [-0.597, -0.540] |

H-C (10%, delays 25/100/200, vs de): -0.273 [-0.289, -0.258] -> MET.

## H-E: burst trigger inert? v2_noburst minus v2 (equivalence margin +-0.05)

- detection (harmful, 10/20%, delays 25-200): +0.001 [-0.003, +0.005] -> equivalent
- benign exhaustion (10/20%, delays 25-200): -0.002 [-0.005, +0.002] -> equivalent

H-E MET (burst trigger inert).

## Validity (H-D)

Budget violations: 0.

False alarms, stable_null and benign/harmful pre-onset, per arm (400 paths x 12 stable_null cells = 4800 paths per arm):

| arm | stable_null false alarms | CP 95% upper |
|---|---|---|
| de | 0/4800 | 0.0008 |
| de_pa | 0/4800 | 0.0008 |
| fixed_reserve | 0/4800 | 0.0008 |
| full_feedback | 0/4800 | 0.0008 |
| paced_gate | 0/4800 | 0.0008 |
| v2 | 0/4800 | 0.0008 |
| v2_noburst | 0/4800 | 0.0008 |
| v2_nopause | 0/4800 | 0.0008 |
| v2_pa | 0/4800 | 0.0008 |

## Pareto table (pooled): detection (harmful strong, delays 25-200, 10/20%) vs benign exhaustion (same budgets/delays) and actual spend

| arm | detection | benign exhaustion | spend frac (harmful) | pending at stop (harmful, mean) | median lag (censored) |
|---|---|---|---|---|---|
| de | 0.469 | 0.253 | 0.687 | 28.7 | 712 |
| de_pa | 0.421 | 0.833 | 0.875 | 21.0 | 600 |
| v2 | 0.465 | 0.104 | 0.666 | 25.2 | 860 |
| v2_noburst | 0.466 | 0.102 | 0.666 | 25.1 | 862 |
| v2_nopause | 0.442 | 0.544 | 0.854 | 19.2 | 938 |
| v2_pa | 0.449 | 0.541 | 0.851 | 19.2 | 931 |
| fixed_reserve | 0.536 | 0.787 | 0.802 | 23.3 | 756 |
| paced_gate | 0.324 | 0.203 | 0.790 | 14.7 | 1054 |
| full_feedback | 0.730 | 0.000 | 1.197 | 44.4 | 600 |

## Detection by cell group (harmful strong, pooled over onsets), arms de / de_pa / v2 / fixed_reserve

| budget | delay | de | de_pa | v2 | fixed_reserve | full_feedback |
|---|---|---|---|---|---|---|
| 10% | 0 | 0.297 | 0.297 | 0.308 | 0.351 | 0.802 |
| 10% | 25 | 0.357 | 0.195 | 0.371 | 0.373 | 0.789 |
| 10% | 100 | 0.398 | 0.163 | 0.393 | 0.344 | 0.738 |
| 10% | 200 | 0.367 | 0.168 | 0.341 | 0.364 | 0.669 |
| 20% | 0 | 0.546 | 0.546 | 0.545 | 0.757 | 0.791 |
| 20% | 25 | 0.635 | 0.703 | 0.638 | 0.757 | 0.782 |
| 20% | 100 | 0.581 | 0.691 | 0.572 | 0.732 | 0.743 |
| 20% | 200 | 0.479 | 0.605 | 0.476 | 0.647 | 0.657 |

## Transient harmful burst (strong, onset .5), detection by arm

| arm | detection (10/20%, delays 25-200) |
|---|---|
| de | 0.093 |
| de_pa | 0.193 |
| fixed_reserve | 0.125 |
| full_feedback | 0.230 |
| paced_gate | 0.033 |
| v2 | 0.066 |
| v2_noburst | 0.064 |
| v2_nopause | 0.066 |
| v2_pa | 0.071 |

## Interpretation and decision (written after the analysis; hypotheses and panel were frozen first)
- H-A NOT MET: against the delay-unaware DE-CuSum on the same SR engine (drain convention), V2's detection difference is -0.004 [-0.013, +0.004] pooled; V2 beats the degenerate never-pause variant de_pa only at 10% (+0.19) and loses to it at 20% (-0.10). No engine-matched detection advantage exists once pending labels are counted (corrects the earlier +0.082).
- H-C MET and large: V2 exhausts the budget on 10% of benign bursts vs DE-CuSum 25% pooled (10% budget, delays 25-200: -0.273 [-0.289,-0.258]); de_pa 83%, calendar reserve 79%. At delay 0 the gap is small (-0.07). So V2's value is budget preservation under delay at equal detection: a Pareto improvement over DE-CuSum on (detection, benign exhaustion), not a detection gain.
- H-E MET: the disagreement-burst trigger is inert (v2_noburst - v2: detection +0.001 [-0.003,+0.005], exhaustion -0.002). V2's behaviour comes from horizon-preserving pacing + evidence pausing (v2_nopause: exhaustion 0.544 vs 0.104). The paper's "disagreement-driven switching" explanation is not supported and must be dropped.
- The calendar reserve has the highest detection (0.536 pooled; 0.757 at 20%) but exhausts on 79% of benign bursts; full feedback reaches 0.73 (information gap remains large). No capped arm dominates.
- Gate 2 outcome per tracker: no robust detection advantage -> the algorithmic-superiority claim is killed; the contribution is detectability/benchmark plus a Pareto statement (V2 matches DE-CuSum's detection with ~2.4x fewer benign-burst exhaustions under delay).
- Phase 3 (M1, pending-aware V2): NOT PURSUED. Condition (pending evidence is the bottleneck) is not supported: the only pending-aware rule tried degenerates to never-pausing (v2_pa == v2_nopause) and does not beat V2; kill criterion applies. A better pending-aware design is not claimed to be impossible.
Raw data: artifacts/kdd_raw/ablate_confirm.csv.gz.

## Post-hoc note on Gate 2 (2026-12-19, added after the result)
H-A (detection superiority over delay-unaware DE-CuSum) was frozen as written and is NOT MET; that record is unchanged. The data do support a different, weaker claim that was not a frozen hypothesis: detection **non-inferiority** with a benign-burst exhaustion **advantage**. V2 - de = -0.004 [-0.013, +0.004], which lies inside a +/-0.02 band; V2 - de on benign exhaustion is -0.273 [-0.289, -0.258] at 10% budget. This reframing is post hoc, chosen after seeing the result, and the +/-0.02 margin was not pre-registered. It should be confirmed on a fresh seed block with a frozen non-inferiority margin before being stated as a confirmed result. Gate 2 stays as the roadmap's decision rule; it was not too strict, since the superiority claim it targets is the one the data reject.

## Correction (2026-12-22): re-run with the horizon fix (U02), tracker 5 / P0.3
Same protocol, panel and seeds (83,000,000+); 374,400 arm-paths, 0 budget violations, 0/4,800 stable-null false alarms per arm. Exhaustion and delay-0 results are unchanged; detection at delays 25-200 falls (late reveals no longer count after the horizon). The hypothesis verdicts are unchanged (H-A not met; H-C met; H-E met) but the text above is pre-correction. Corrected values:
- H-A: V2 minus DE-CuSum pooled **-0.013 [-0.021, -0.004]** (was -0.004 [-0.013, +0.004]); 10% budget **-0.021 [-0.036, -0.007]**, 20% -0.004 [-0.010, +0.002]. The 10%-only lower bound is below -0.03; the pooled bound is within it. V2 minus de_pa +0.171 (10%), -0.106 (20%).
- H-E: trigger removal +0.002 [-0.003, +0.006] on detection (was +0.001).
- Pooled detection / benign exhaustion: de 0.466 / 0.253; v2 0.453 / 0.104; v2_noburst 0.455 / 0.102; v2_nopause 0.416 / 0.544; de_pa 0.421 / 0.833; v2_pa 0.423 / 0.541; fixed_reserve 0.531 / 0.787; paced_gate 0.322 / 0.203; full feedback 0.730.
Full regenerated output: docs/kdd_delay2_results_corrected.md. Data: artifacts/kdd_raw/ablate_confirm.csv.gz (replaced; the pre-fix archive is in git history).
