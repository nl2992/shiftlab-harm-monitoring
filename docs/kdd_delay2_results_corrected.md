# Phase 2 confirmatory results (seeds 83,000,000+, drain=True, SR engine, family A, 400 reps/cell)
rows 374400; budget violations (capped arms): 0

## H-A: V2 minus comparator, harmful burst, strong, delays 25/100/200, pooled over onsets (paired)

| budget | vs de | vs de_pa | vs v2_noburst |
|---|---|---|---|
| 10% | -0.021 [-0.036, -0.007] | +0.171 [+0.154, +0.189] | -0.006 [-0.013, +0.001] |
| 20% | -0.004 [-0.010, +0.002] | -0.106 [-0.121, -0.092] | +0.003 [-0.001, +0.007] |

Pooled (10% and 20%): V2-de -0.013 [-0.021, -0.004]; V2-de_pa +0.033 [+0.021, +0.044]. H-A NOT MET (needs both lower bounds > 0).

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

- detection (harmful, 10/20%, delays 25-200): +0.002 [-0.003, +0.006] -> equivalent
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
| de | 0.466 | 0.253 | 0.687 | 29.3 | 712 |
| de_pa | 0.421 | 0.833 | 0.875 | 21.0 | 600 |
| v2 | 0.453 | 0.104 | 0.666 | 27.2 | 860 |
| v2_noburst | 0.455 | 0.102 | 0.666 | 27.1 | 862 |
| v2_nopause | 0.416 | 0.544 | 0.854 | 24.7 | 938 |
| v2_pa | 0.423 | 0.541 | 0.851 | 24.8 | 931 |
| fixed_reserve | 0.531 | 0.787 | 0.802 | 24.3 | 756 |
| paced_gate | 0.322 | 0.203 | 0.790 | 15.4 | 1054 |
| full_feedback | 0.730 | 0.000 | 1.197 | 44.4 | 600 |

## Detection by cell group (harmful strong, pooled over onsets), arms de / de_pa / v2 / fixed_reserve

| budget | delay | de | de_pa | v2 | fixed_reserve | full_feedback |
|---|---|---|---|---|---|---|
| 10% | 0 | 0.297 | 0.297 | 0.308 | 0.351 | 0.802 |
| 10% | 25 | 0.357 | 0.195 | 0.364 | 0.373 | 0.789 |
| 10% | 100 | 0.392 | 0.163 | 0.368 | 0.344 | 0.738 |
| 10% | 200 | 0.356 | 0.168 | 0.307 | 0.360 | 0.669 |
| 20% | 0 | 0.546 | 0.546 | 0.545 | 0.757 | 0.791 |
| 20% | 25 | 0.635 | 0.703 | 0.637 | 0.757 | 0.782 |
| 20% | 100 | 0.580 | 0.691 | 0.572 | 0.726 | 0.743 |
| 20% | 200 | 0.477 | 0.605 | 0.472 | 0.627 | 0.657 |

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
