# KDD dev benchmark: results (development seeds; exploratory, no claims)

## Findings that change the plan (read first; all from development seeds, 100 paired reps/cell)
1. **Reproduced failure.** At r=10% in a harmful burst (A, rho 0.08 -> 0.41), fixed gating, fixed+GRAPA, uniform-temporal and fixed-reserve exhaust the budget in 96-100% of paths (fixed gating covers only ~65% of the horizon, i.e. dies ~360 events after onset). Paced gating exhausts in ~35-43%. Uniform HT exhausts in 48-62% even on the stable null (it labels agreements).
2. **Moderate harm is nearly undetectable at high disagreement, even with full feedback** (0.02 at rho1=0.41, A, r=10%). With moderate excess 0.2 (2x eps) the per-event signal 0.1 against sd ~1.7 is too small for the 1200 post-onset events. This is an information limit (relevant to Theorem 2), not a monitor bug. Primary confirmatory harm level must be 'strong' (excess 0.3) or the horizon/size changed; recorded as a protocol amendment candidate (to be frozen before validation).
3. **The evidence engine dominates.** Replacing the equal-weight stake mixture with an SR started mixture lifts detection e.g. silent deterioration A r=10% from 0.07-0.08 to 0.71-0.72 and rho1=0.12 from 0.03-0.06 to 0.47-0.53. GRAPA (as implemented, Kelly stake from past data) gives no lift. So any comparison must give all arms the SR engine; otherwise the "gain" is mostly engine, not acquisition.
4. **Predictable pausing is strong.** The DE-CuSum-style arm (stake 0 while OFF, ~53% of budget spent) matches full feedback with the mix engine under strong harm (0.55 vs 0.57) and beats every gated arm with the mix engine; under strong harm gated+SR reaches only 0.22 (fixed+SR 0.18).
5. **Benign bursts**: no false alarms in any arm (0 of 100 per cell); but fixed/uniform-temporal/fixed-reserve exhaust the whole budget on benign bursts (100%), i.e. waste the reserve exactly as the roadmap predicted. Paced exhausts 31%, DE-CuSum 6%.
6. Transient bursts (400 events) are essentially undetected by every arm at these settings (<=9%).
Consequence for the roadmap: the algorithm V1-V3 must be built on SR engine + predictable pausing, and must be compared against `de_cusum_style` and `*@sr` arms with tuned (validation-only) hyperparameters. A win over `paced_gate@sr` alone would not be a win over the strongest comparators.


Protocol `kdd_dev_benchmark_protocol.md`. 100 paired reps per cell, seeds 70000000 + 1000*cell + rep. Detection counts alarms at or after onset; delay is mean censored delay (n - onset if undetected).

### family A, harmful_burst, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.04 | 1165.76 | 0.89 | 0.48 | 0.68 | 116.58 |
| fixed_gate | 0.00 | 1200.00 | 0.60 | 1.00 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.60 | 1.00 | 1.00 | 120.00 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.60 | 1.00 | 1.00 | 120.00 |
| fixed_reserve | 0.00 | 1200.00 | 0.80 | 1.00 | 1.00 | 120.00 |
| front_loaded | 0.00 | 1200.00 | 0.98 | 0.08 | 0.88 | 120.00 |
| full_feedback | 0.02 | 1197.36 | 1.00 | 0.00 | 4.89 | 119.74 |
| paced_gate | 0.00 | 1200.00 | 0.89 | 0.94 | 1.00 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.89 | 0.94 | 1.00 | 120.00 |
| paced_gate@sr | 0.01 | 1197.43 | 0.89 | 0.93 | 1.00 | 119.74 |
| uniform_ht | 0.01 | 1194.16 | 0.96 | 0.51 | 0.96 | 119.42 |
| uniform_temporal | 0.00 | 1200.00 | 0.90 | 1.00 | 1.00 | 120.00 |

### family A, silent_deterioration, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.37 | 1040.80 | 1.00 | 0.00 | 0.23 | 104.12 |
| fixed_gate | 0.00 | 1200.00 | 0.91 | 0.57 | 0.94 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.91 | 0.57 | 0.94 | 120.00 |
| fixed_gate@sr | 0.14 | 1161.82 | 0.92 | 0.47 | 0.94 | 116.20 |
| fixed_reserve | 0.09 | 1180.49 | 0.99 | 0.51 | 0.97 | 118.06 |
| front_loaded | 0.00 | 1200.00 | 0.98 | 0.03 | 0.82 | 120.00 |
| full_feedback | 0.03 | 1193.80 | 1.00 | 0.00 | 1.59 | 119.38 |
| paced_gate | 0.02 | 1191.60 | 0.94 | 0.85 | 0.99 | 119.16 |
| paced_gate@grapa | 0.01 | 1195.59 | 0.94 | 0.86 | 1.00 | 119.56 |
| paced_gate@sr | 0.20 | 1129.57 | 0.95 | 0.69 | 0.98 | 112.98 |
| uniform_ht | 0.00 | 1200.00 | 0.97 | 0.52 | 0.97 | 120.00 |
| uniform_temporal | 0.01 | 1199.73 | 0.99 | 0.71 | 1.00 | 119.97 |

### family A, transient_harmful_burst, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.02 | 1182.53 | 0.97 | 0.10 | 0.30 | 39.46 |
| fixed_gate | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 40.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 40.00 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 40.00 |
| fixed_reserve | 0.02 | 1184.32 | 0.96 | 0.85 | 0.99 | 39.77 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.82 | 40.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 2.69 | 40.00 |
| paced_gate | 0.00 | 1200.00 | 0.92 | 0.87 | 1.00 | 40.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.92 | 0.87 | 1.00 | 40.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.92 | 0.87 | 1.00 | 40.00 |
| uniform_ht | 0.00 | 1200.00 | 0.97 | 0.43 | 0.96 | 40.00 |
| uniform_temporal | 0.00 | 1200.00 | 1.00 | 0.58 | 0.99 | 40.00 |

### family A, recurring_bursts, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.01 | 1188.80 | 0.94 | 0.28 | 0.50 | 79.28 |
| fixed_gate | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 80.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 80.00 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.61 | 1.00 | 1.00 | 80.00 |
| fixed_reserve | 0.00 | 1200.00 | 0.85 | 1.00 | 1.00 | 80.00 |
| front_loaded | 0.00 | 1200.00 | 0.99 | 0.03 | 0.84 | 80.00 |
| full_feedback | 0.01 | 1197.93 | 1.00 | 0.00 | 3.78 | 79.99 |
| paced_gate | 0.00 | 1200.00 | 0.85 | 0.88 | 1.00 | 80.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.85 | 0.88 | 1.00 | 80.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.85 | 0.88 | 1.00 | 80.00 |
| uniform_ht | 0.00 | 1200.00 | 0.96 | 0.54 | 0.97 | 80.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.94 | 0.86 | 1.00 | 80.00 |

### family A, gradual_deterioration, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.05 | 976.90 | 0.95 | 0.36 | 0.55 | 77.77 |
| fixed_gate | 0.00 | 999.00 | 0.69 | 1.00 | 1.00 | 79.95 |
| fixed_gate@grapa | 0.00 | 999.00 | 0.69 | 1.00 | 1.00 | 79.95 |
| fixed_gate@sr | 0.00 | 999.00 | 0.69 | 1.00 | 1.00 | 79.95 |
| fixed_reserve | 0.00 | 999.00 | 0.85 | 1.00 | 1.00 | 79.95 |
| front_loaded | 0.00 | 999.00 | 0.98 | 0.07 | 0.86 | 79.95 |
| full_feedback | 0.00 | 999.00 | 1.00 | 0.00 | 4.09 | 79.95 |
| paced_gate | 0.00 | 999.00 | 0.89 | 0.97 | 1.00 | 79.95 |
| paced_gate@grapa | 0.00 | 999.00 | 0.89 | 0.97 | 1.00 | 79.95 |
| paced_gate@sr | 0.00 | 999.00 | 0.89 | 0.97 | 1.00 | 79.95 |
| uniform_ht | 0.01 | 993.01 | 0.97 | 0.50 | 0.97 | 79.35 |
| uniform_temporal | 0.00 | 999.00 | 0.91 | 1.00 | 1.00 | 79.95 |

### family A, nulls, r=0.05

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.00 | 0.13 | 0.97 | 0.47 |
| benign:fixed_gate | 0.00 | 1.00 | 0.59 | 1.00 |
| benign:fixed_gate@grapa | 0.00 | 1.00 | 0.59 | 1.00 |
| benign:fixed_gate@sr | 0.00 | 1.00 | 0.59 | 1.00 |
| benign:fixed_reserve | 0.00 | 1.00 | 0.80 | 1.00 |
| benign:front_loaded | 0.00 | 0.08 | 0.98 | 0.88 |
| benign:full_feedback | 0.00 | 0.00 | 1.00 | 4.91 |
| benign:paced_gate | 0.00 | 0.96 | 0.89 | 1.00 |
| benign:paced_gate@grapa | 0.00 | 0.96 | 0.89 | 1.00 |
| benign:paced_gate@sr | 0.00 | 0.96 | 0.89 | 1.00 |
| benign:uniform_ht | 0.00 | 0.60 | 0.96 | 0.97 |
| benign:uniform_temporal | 0.00 | 1.00 | 0.90 | 1.00 |
| stable:de_cusum_style | 0.00 | 0.00 | 1.00 | 0.09 |
| stable:fixed_gate | 0.00 | 0.49 | 0.92 | 0.93 |
| stable:fixed_gate@grapa | 0.00 | 0.49 | 0.92 | 0.93 |
| stable:fixed_gate@sr | 0.00 | 0.49 | 0.92 | 0.93 |
| stable:fixed_reserve | 0.00 | 0.54 | 0.99 | 0.98 |
| stable:front_loaded | 0.00 | 0.00 | 1.00 | 0.80 |
| stable:full_feedback | 0.00 | 0.00 | 1.00 | 1.58 |
| stable:paced_gate | 0.00 | 0.87 | 0.94 | 1.00 |
| stable:paced_gate@grapa | 0.00 | 0.87 | 0.94 | 1.00 |
| stable:paced_gate@sr | 0.00 | 0.87 | 0.94 | 1.00 |
| stable:uniform_ht | 0.00 | 0.47 | 0.97 | 0.96 |
| stable:uniform_temporal | 0.00 | 0.66 | 0.99 | 0.99 |

### family A, harmful_burst, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.08 | 1132.75 | 0.95 | 0.29 | 0.53 | 113.28 |
| fixed_gate | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 120.00 |
| fixed_gate@sr | 0.01 | 1189.73 | 0.65 | 0.99 | 1.00 | 118.97 |
| fixed_reserve | 0.00 | 1200.00 | 0.87 | 1.00 | 1.00 | 120.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.44 | 120.00 |
| full_feedback | 0.02 | 1191.00 | 1.00 | 0.00 | 2.44 | 119.10 |
| paced_gate | 0.01 | 1198.41 | 0.99 | 0.35 | 0.97 | 119.84 |
| paced_gate@grapa | 0.01 | 1198.41 | 0.99 | 0.35 | 0.97 | 119.84 |
| paced_gate@sr | 0.05 | 1187.45 | 0.99 | 0.34 | 0.97 | 118.75 |
| uniform_ht | 0.02 | 1192.02 | 0.97 | 0.62 | 0.98 | 119.20 |
| uniform_temporal | 0.00 | 1200.00 | 0.94 | 1.00 | 1.00 | 120.00 |

### family A, silent_deterioration, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.32 | 1070.56 | 1.00 | 0.00 | 0.13 | 107.09 |
| fixed_gate | 0.07 | 1185.42 | 1.00 | 0.00 | 0.79 | 118.55 |
| fixed_gate@grapa | 0.06 | 1189.26 | 1.00 | 0.00 | 0.79 | 118.93 |
| fixed_gate@sr | 0.72 | 925.89 | 1.00 | 0.00 | 0.70 | 92.66 |
| fixed_reserve | 0.22 | 1134.40 | 1.00 | 0.00 | 0.66 | 113.46 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.41 | 120.00 |
| full_feedback | 0.08 | 1180.41 | 1.00 | 0.00 | 0.79 | 118.05 |
| paced_gate | 0.08 | 1178.78 | 1.00 | 0.00 | 0.78 | 117.89 |
| paced_gate@grapa | 0.09 | 1182.99 | 1.00 | 0.00 | 0.78 | 118.31 |
| paced_gate@sr | 0.71 | 929.52 | 1.00 | 0.00 | 0.70 | 93.02 |
| uniform_ht | 0.01 | 1199.06 | 0.98 | 0.43 | 0.97 | 119.91 |
| uniform_temporal | 0.08 | 1180.40 | 1.00 | 0.00 | 0.79 | 118.05 |

### family A, transient_harmful_burst, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.02 | 1181.71 | 1.00 | 0.02 | 0.23 | 39.77 |
| fixed_gate | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 40.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 40.00 |
| fixed_gate@sr | 0.02 | 1180.80 | 0.66 | 0.98 | 1.00 | 39.68 |
| fixed_reserve | 0.00 | 1200.00 | 1.00 | 0.43 | 0.99 | 40.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.41 | 40.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 1.35 | 40.00 |
| paced_gate | 0.00 | 1200.00 | 1.00 | 0.00 | 0.87 | 40.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.00 | 0.87 | 40.00 |
| paced_gate@sr | 0.00 | 1200.00 | 1.00 | 0.00 | 0.87 | 40.00 |
| uniform_ht | 0.00 | 1200.00 | 0.97 | 0.53 | 0.98 | 40.00 |
| uniform_temporal | 0.00 | 1200.00 | 1.00 | 0.15 | 0.99 | 40.00 |

### family A, recurring_bursts, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.04 | 1173.18 | 0.98 | 0.17 | 0.41 | 78.69 |
| fixed_gate | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 80.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.65 | 1.00 | 1.00 | 80.00 |
| fixed_gate@sr | 0.01 | 1190.37 | 0.65 | 0.99 | 1.00 | 79.44 |
| fixed_reserve | 0.01 | 1191.43 | 0.91 | 0.97 | 1.00 | 79.54 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.44 | 80.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 1.91 | 80.00 |
| paced_gate | 0.00 | 1200.00 | 0.98 | 0.32 | 0.96 | 80.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.98 | 0.32 | 0.96 | 80.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.98 | 0.32 | 0.96 | 80.00 |
| uniform_ht | 0.02 | 1192.88 | 0.97 | 0.51 | 0.97 | 79.69 |
| uniform_temporal | 0.00 | 1200.00 | 0.97 | 0.73 | 1.00 | 80.00 |

### family A, gradual_deterioration, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.06 | 978.37 | 0.99 | 0.22 | 0.45 | 77.92 |
| fixed_gate | 0.00 | 999.00 | 0.75 | 1.00 | 1.00 | 79.95 |
| fixed_gate@grapa | 0.00 | 999.00 | 0.75 | 1.00 | 1.00 | 79.95 |
| fixed_gate@sr | 0.01 | 993.45 | 0.75 | 0.99 | 1.00 | 79.40 |
| fixed_reserve | 0.00 | 999.00 | 0.91 | 1.00 | 1.00 | 79.95 |
| front_loaded | 0.00 | 999.00 | 1.00 | 0.00 | 0.43 | 79.95 |
| full_feedback | 0.00 | 999.00 | 1.00 | 0.00 | 2.04 | 79.95 |
| paced_gate | 0.00 | 999.00 | 0.99 | 0.21 | 0.96 | 79.95 |
| paced_gate@grapa | 0.00 | 999.00 | 0.99 | 0.21 | 0.96 | 79.95 |
| paced_gate@sr | 0.01 | 996.58 | 0.99 | 0.20 | 0.96 | 79.71 |
| uniform_ht | 0.00 | 999.00 | 0.98 | 0.45 | 0.97 | 79.95 |
| uniform_temporal | 0.00 | 999.00 | 0.94 | 1.00 | 1.00 | 79.95 |

### family A, nulls, r=0.1

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.00 | 0.06 | 0.99 | 0.28 |
| benign:fixed_gate | 0.00 | 1.00 | 0.65 | 1.00 |
| benign:fixed_gate@grapa | 0.00 | 1.00 | 0.65 | 1.00 |
| benign:fixed_gate@sr | 0.00 | 1.00 | 0.65 | 1.00 |
| benign:fixed_reserve | 0.00 | 1.00 | 0.88 | 1.00 |
| benign:front_loaded | 0.00 | 0.00 | 1.00 | 0.44 |
| benign:full_feedback | 0.00 | 0.00 | 1.00 | 2.45 |
| benign:paced_gate | 0.00 | 0.31 | 0.99 | 0.97 |
| benign:paced_gate@grapa | 0.00 | 0.31 | 0.99 | 0.97 |
| benign:paced_gate@sr | 0.00 | 0.31 | 0.99 | 0.97 |
| benign:uniform_ht | 0.00 | 0.49 | 0.98 | 0.97 |
| benign:uniform_temporal | 0.00 | 1.00 | 0.94 | 1.00 |
| stable:de_cusum_style | 0.00 | 0.00 | 1.00 | 0.04 |
| stable:fixed_gate | 0.00 | 0.00 | 1.00 | 0.80 |
| stable:fixed_gate@grapa | 0.00 | 0.00 | 1.00 | 0.80 |
| stable:fixed_gate@sr | 0.00 | 0.00 | 1.00 | 0.80 |
| stable:fixed_reserve | 0.00 | 0.00 | 1.00 | 0.68 |
| stable:front_loaded | 0.00 | 0.00 | 1.00 | 0.41 |
| stable:full_feedback | 0.00 | 0.00 | 1.00 | 0.80 |
| stable:paced_gate | 0.00 | 0.00 | 1.00 | 0.79 |
| stable:paced_gate@grapa | 0.00 | 0.00 | 1.00 | 0.79 |
| stable:paced_gate@sr | 0.00 | 0.00 | 1.00 | 0.79 |
| stable:uniform_ht | 0.00 | 0.54 | 0.97 | 0.98 |
| stable:uniform_temporal | 0.00 | 0.00 | 1.00 | 0.80 |

### family A, harmful_burst, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.21 | 1118.65 | 1.00 | 0.02 | 0.38 | 111.89 |
| fixed_gate | 0.00 | 1200.00 | 0.89 | 1.00 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.01 | 1196.26 | 0.89 | 0.99 | 1.00 | 119.63 |
| fixed_gate@sr | 0.27 | 1053.99 | 0.92 | 0.73 | 0.94 | 105.43 |
| fixed_reserve | 0.07 | 1168.97 | 0.99 | 0.92 | 0.99 | 116.90 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.22 | 120.00 |
| full_feedback | 0.02 | 1198.19 | 1.00 | 0.00 | 1.23 | 119.82 |
| paced_gate | 0.00 | 1200.00 | 1.00 | 0.00 | 0.76 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.00 | 0.76 | 120.00 |
| paced_gate@sr | 0.12 | 1152.51 | 1.00 | 0.00 | 0.74 | 115.26 |
| uniform_ht | 0.05 | 1177.15 | 0.98 | 0.49 | 0.98 | 117.72 |
| uniform_temporal | 0.00 | 1200.00 | 0.98 | 0.99 | 1.00 | 120.00 |

### family A, silent_deterioration, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.37 | 1032.89 | 1.00 | 0.00 | 0.06 | 103.33 |
| fixed_gate | 0.11 | 1182.74 | 1.00 | 0.00 | 0.40 | 118.28 |
| fixed_gate@grapa | 0.12 | 1184.19 | 1.00 | 0.00 | 0.40 | 118.43 |
| fixed_gate@sr | 0.82 | 893.24 | 1.00 | 0.00 | 0.35 | 89.41 |
| fixed_reserve | 0.26 | 1129.57 | 1.00 | 0.00 | 0.33 | 112.98 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.20 | 120.00 |
| full_feedback | 0.11 | 1182.74 | 1.00 | 0.00 | 0.40 | 118.28 |
| paced_gate | 0.11 | 1182.74 | 1.00 | 0.00 | 0.40 | 118.28 |
| paced_gate@grapa | 0.12 | 1184.19 | 1.00 | 0.00 | 0.40 | 118.43 |
| paced_gate@sr | 0.82 | 893.24 | 1.00 | 0.00 | 0.35 | 89.41 |
| uniform_ht | 0.01 | 1195.76 | 0.99 | 0.43 | 0.98 | 119.58 |
| uniform_temporal | 0.11 | 1182.74 | 1.00 | 0.00 | 0.40 | 118.28 |

### family A, transient_harmful_burst, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.02 | 1180.55 | 1.00 | 0.00 | 0.10 | 39.66 |
| fixed_gate | 0.00 | 1200.00 | 1.00 | 0.00 | 0.68 | 40.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.00 | 0.68 | 40.00 |
| fixed_gate@sr | 0.03 | 1180.50 | 1.00 | 0.00 | 0.67 | 39.95 |
| fixed_reserve | 0.00 | 1200.00 | 1.00 | 0.00 | 0.62 | 40.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.21 | 40.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 0.68 | 40.00 |
| paced_gate | 0.00 | 1200.00 | 1.00 | 0.00 | 0.55 | 40.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.00 | 0.55 | 40.00 |
| paced_gate@sr | 0.01 | 1190.92 | 1.00 | 0.00 | 0.55 | 39.89 |
| uniform_ht | 0.00 | 1200.00 | 0.98 | 0.45 | 0.98 | 40.00 |
| uniform_temporal | 0.00 | 1200.00 | 1.00 | 0.00 | 0.68 | 40.00 |

### family A, recurring_bursts, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.01 | 1197.52 | 1.00 | 0.00 | 0.20 | 79.95 |
| fixed_gate | 0.00 | 1200.00 | 1.00 | 0.11 | 0.95 | 80.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.11 | 0.95 | 80.00 |
| fixed_gate@sr | 0.15 | 1130.31 | 1.00 | 0.08 | 0.91 | 76.83 |
| fixed_reserve | 0.02 | 1194.74 | 1.00 | 0.00 | 0.89 | 79.88 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.22 | 80.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 0.95 | 80.00 |
| paced_gate | 0.00 | 1200.00 | 1.00 | 0.00 | 0.69 | 80.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.00 | 0.69 | 80.00 |
| paced_gate@sr | 0.03 | 1188.85 | 1.00 | 0.00 | 0.69 | 79.49 |
| uniform_ht | 0.01 | 1197.72 | 0.98 | 0.37 | 0.98 | 79.97 |
| uniform_temporal | 0.00 | 1200.00 | 1.00 | 0.00 | 0.94 | 80.00 |

### family A, gradual_deterioration, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.11 | 958.35 | 1.00 | 0.00 | 0.23 | 75.91 |
| fixed_gate | 0.01 | 998.65 | 0.99 | 0.70 | 0.99 | 79.92 |
| fixed_gate@grapa | 0.01 | 997.73 | 0.99 | 0.70 | 0.99 | 79.82 |
| fixed_gate@sr | 0.16 | 947.98 | 0.99 | 0.60 | 0.95 | 74.86 |
| fixed_reserve | 0.02 | 993.39 | 1.00 | 0.11 | 0.95 | 79.39 |
| front_loaded | 0.00 | 999.00 | 1.00 | 0.00 | 0.21 | 79.95 |
| full_feedback | 0.01 | 998.65 | 1.00 | 0.00 | 1.02 | 79.92 |
| paced_gate | 0.00 | 999.00 | 1.00 | 0.00 | 0.71 | 79.95 |
| paced_gate@grapa | 0.00 | 999.00 | 1.00 | 0.00 | 0.71 | 79.95 |
| paced_gate@sr | 0.04 | 986.77 | 1.00 | 0.00 | 0.70 | 78.73 |
| uniform_ht | 0.01 | 998.91 | 0.98 | 0.57 | 0.99 | 79.94 |
| uniform_temporal | 0.01 | 998.65 | 1.00 | 0.70 | 0.99 | 79.92 |

### family A, nulls, r=0.2

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.00 | 0.02 | 1.00 | 0.16 |
| benign:fixed_gate | 0.00 | 1.00 | 0.89 | 1.00 |
| benign:fixed_gate@grapa | 0.00 | 1.00 | 0.89 | 1.00 |
| benign:fixed_gate@sr | 0.00 | 1.00 | 0.89 | 1.00 |
| benign:fixed_reserve | 0.00 | 0.99 | 0.98 | 1.00 |
| benign:front_loaded | 0.00 | 0.00 | 1.00 | 0.22 |
| benign:full_feedback | 0.00 | 0.00 | 1.00 | 1.23 |
| benign:paced_gate | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:paced_gate@grapa | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:paced_gate@sr | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:uniform_ht | 0.00 | 0.53 | 0.98 | 0.99 |
| benign:uniform_temporal | 0.00 | 0.98 | 0.98 | 1.00 |
| stable:de_cusum_style | 0.00 | 0.00 | 1.00 | 0.02 |
| stable:fixed_gate | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:fixed_gate@grapa | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:fixed_gate@sr | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:fixed_reserve | 0.00 | 0.00 | 1.00 | 0.34 |
| stable:front_loaded | 0.00 | 0.00 | 1.00 | 0.21 |
| stable:full_feedback | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:paced_gate | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:paced_gate@grapa | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:paced_gate@sr | 0.00 | 0.00 | 1.00 | 0.40 |
| stable:uniform_ht | 0.00 | 0.54 | 0.98 | 0.99 |
| stable:uniform_temporal | 0.00 | 0.00 | 1.00 | 0.40 |

### family B, harmful_burst, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.07 | 1141.84 | 0.87 | 0.53 | 0.70 | 114.19 |
| fixed_gate | 0.00 | 1200.00 | 0.59 | 1.00 | 0.99 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.59 | 1.00 | 0.99 | 120.00 |
| fixed_gate@sr | 0.01 | 1191.85 | 0.59 | 0.99 | 0.99 | 119.19 |
| fixed_reserve | 0.01 | 1191.70 | 0.74 | 0.99 | 0.99 | 119.17 |
| front_loaded | 0.00 | 1200.00 | 0.90 | 0.23 | 0.78 | 120.00 |
| full_feedback | 0.05 | 1183.58 | 1.00 | 0.00 | 4.82 | 118.36 |
| paced_gate | 0.00 | 1200.00 | 0.87 | 0.87 | 0.98 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.87 | 0.87 | 0.98 | 120.00 |
| paced_gate@sr | 0.01 | 1196.60 | 0.87 | 0.86 | 0.98 | 119.66 |
| uniform_ht | 0.00 | 1200.00 | 0.96 | 0.46 | 0.96 | 120.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.85 | 1.00 | 0.99 | 120.00 |

### family B, silent_deterioration, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.39 | 988.85 | 1.00 | 0.00 | 0.20 | 98.92 |
| fixed_gate | 0.05 | 1178.81 | 0.82 | 0.59 | 0.86 | 117.89 |
| fixed_gate@grapa | 0.04 | 1183.15 | 0.82 | 0.60 | 0.86 | 118.32 |
| fixed_gate@sr | 0.31 | 1010.27 | 0.86 | 0.40 | 0.83 | 101.06 |
| fixed_reserve | 0.27 | 1066.24 | 0.98 | 0.38 | 0.88 | 106.65 |
| front_loaded | 0.00 | 1200.00 | 0.86 | 0.24 | 0.75 | 118.80 |
| full_feedback | 0.22 | 1101.77 | 1.00 | 0.00 | 1.56 | 110.20 |
| paced_gate | 0.03 | 1189.16 | 0.95 | 0.56 | 0.95 | 118.92 |
| paced_gate@grapa | 0.04 | 1183.01 | 0.95 | 0.55 | 0.95 | 118.30 |
| paced_gate@sr | 0.47 | 1001.94 | 0.98 | 0.28 | 0.90 | 100.24 |
| uniform_ht | 0.00 | 1200.00 | 0.96 | 0.59 | 0.96 | 120.00 |
| uniform_temporal | 0.10 | 1161.23 | 0.98 | 0.49 | 0.95 | 116.13 |

### family B, transient_harmful_burst, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.03 | 1167.49 | 0.94 | 0.18 | 0.35 | 39.15 |
| fixed_gate | 0.00 | 1200.00 | 0.66 | 0.87 | 0.97 | 40.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.66 | 0.87 | 0.97 | 40.00 |
| fixed_gate@sr | 0.01 | 1191.81 | 0.66 | 0.86 | 0.97 | 39.98 |
| fixed_reserve | 0.00 | 1200.00 | 0.87 | 0.78 | 0.98 | 40.00 |
| front_loaded | 0.00 | 1200.00 | 0.91 | 0.17 | 0.73 | 40.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 2.68 | 40.00 |
| paced_gate | 0.00 | 1200.00 | 0.92 | 0.64 | 0.96 | 40.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.92 | 0.64 | 0.96 | 40.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.92 | 0.64 | 0.96 | 40.00 |
| uniform_ht | 0.00 | 1200.00 | 0.96 | 0.55 | 0.96 | 40.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.97 | 0.59 | 0.98 | 40.00 |

### family B, recurring_bursts, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.04 | 1178.83 | 0.91 | 0.28 | 0.53 | 78.09 |
| fixed_gate | 0.00 | 1200.00 | 0.62 | 0.94 | 0.97 | 78.40 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.62 | 0.95 | 0.98 | 79.20 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.61 | 0.96 | 0.99 | 80.00 |
| fixed_reserve | 0.00 | 1200.00 | 0.79 | 0.95 | 0.99 | 80.00 |
| front_loaded | 0.00 | 1200.00 | 0.88 | 0.28 | 0.78 | 78.40 |
| full_feedback | 0.03 | 1189.45 | 1.00 | 0.00 | 3.72 | 77.95 |
| paced_gate | 0.00 | 1200.00 | 0.85 | 0.89 | 0.98 | 80.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.85 | 0.89 | 0.98 | 80.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.85 | 0.89 | 0.98 | 80.00 |
| uniform_ht | 0.00 | 1200.00 | 0.94 | 0.60 | 0.96 | 80.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.88 | 0.92 | 0.98 | 79.20 |

### family B, gradual_deterioration, r=0.05

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.08 | 953.37 | 0.96 | 0.29 | 0.53 | 75.58 |
| fixed_gate | 0.00 | 999.00 | 0.70 | 0.99 | 0.99 | 79.15 |
| fixed_gate@grapa | 0.00 | 999.00 | 0.70 | 0.99 | 0.99 | 79.15 |
| fixed_gate@sr | 0.00 | 999.00 | 0.69 | 1.00 | 0.99 | 79.95 |
| fixed_reserve | 0.00 | 999.00 | 0.82 | 1.00 | 0.99 | 79.95 |
| front_loaded | 0.00 | 999.00 | 0.91 | 0.23 | 0.77 | 79.15 |
| full_feedback | 0.01 | 997.76 | 1.00 | 0.00 | 4.01 | 79.03 |
| paced_gate | 0.00 | 999.00 | 0.88 | 0.88 | 0.98 | 79.95 |
| paced_gate@grapa | 0.00 | 999.00 | 0.88 | 0.88 | 0.98 | 79.95 |
| paced_gate@sr | 0.00 | 999.00 | 0.88 | 0.88 | 0.98 | 79.95 |
| uniform_ht | 0.01 | 996.83 | 0.95 | 0.62 | 0.96 | 79.73 |
| uniform_temporal | 0.00 | 999.00 | 0.86 | 1.00 | 0.99 | 79.95 |

### family B, nulls, r=0.05

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.00 | 0.19 | 0.95 | 0.43 |
| benign:fixed_gate | 0.00 | 1.00 | 0.62 | 0.99 |
| benign:fixed_gate@grapa | 0.00 | 1.00 | 0.62 | 0.99 |
| benign:fixed_gate@sr | 0.00 | 1.00 | 0.62 | 0.99 |
| benign:fixed_reserve | 0.00 | 1.00 | 0.77 | 0.99 |
| benign:front_loaded | 0.01 | 0.21 | 0.91 | 0.79 |
| benign:full_feedback | 0.01 | 0.00 | 1.00 | 4.85 |
| benign:paced_gate | 0.00 | 0.95 | 0.87 | 0.99 |
| benign:paced_gate@grapa | 0.00 | 0.95 | 0.87 | 0.99 |
| benign:paced_gate@sr | 0.00 | 0.95 | 0.87 | 0.99 |
| benign:uniform_ht | 0.00 | 0.49 | 0.96 | 0.94 |
| benign:uniform_temporal | 0.00 | 0.99 | 0.86 | 0.99 |
| stable:de_cusum_style | 0.00 | 0.00 | 1.00 | 0.11 |
| stable:fixed_gate | 0.00 | 0.62 | 0.82 | 0.86 |
| stable:fixed_gate@grapa | 0.00 | 0.62 | 0.82 | 0.86 |
| stable:fixed_gate@sr | 0.00 | 0.62 | 0.82 | 0.86 |
| stable:fixed_reserve | 0.00 | 0.51 | 0.97 | 0.92 |
| stable:front_loaded | 0.00 | 0.15 | 0.92 | 0.72 |
| stable:full_feedback | 0.00 | 0.00 | 1.00 | 1.56 |
| stable:paced_gate | 0.01 | 0.46 | 0.95 | 0.92 |
| stable:paced_gate@grapa | 0.01 | 0.46 | 0.95 | 0.92 |
| stable:paced_gate@sr | 0.00 | 0.46 | 0.95 | 0.93 |
| stable:uniform_ht | 0.00 | 0.54 | 0.95 | 0.95 |
| stable:uniform_temporal | 0.00 | 0.57 | 0.98 | 0.96 |

### family B, harmful_burst, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.17 | 1081.77 | 0.97 | 0.25 | 0.52 | 104.59 |
| fixed_gate | 0.00 | 1200.00 | 0.66 | 1.00 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.66 | 1.00 | 1.00 | 120.00 |
| fixed_gate@sr | 0.06 | 1145.25 | 0.68 | 0.94 | 0.99 | 114.53 |
| fixed_reserve | 0.02 | 1188.80 | 0.85 | 0.98 | 0.99 | 118.88 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.45 | 120.00 |
| full_feedback | 0.12 | 1166.38 | 1.00 | 0.00 | 2.38 | 116.65 |
| paced_gate | 0.00 | 1200.00 | 0.98 | 0.39 | 0.94 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.98 | 0.39 | 0.94 | 120.00 |
| paced_gate@sr | 0.03 | 1183.48 | 0.98 | 0.39 | 0.94 | 118.35 |
| uniform_ht | 0.01 | 1189.66 | 0.97 | 0.57 | 0.97 | 118.97 |
| uniform_temporal | 0.00 | 1200.00 | 0.92 | 1.00 | 1.00 | 120.00 |

### family B, silent_deterioration, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.47 | 902.06 | 1.00 | 0.00 | 0.09 | 90.25 |
| fixed_gate | 0.26 | 1089.22 | 1.00 | 0.03 | 0.71 | 107.75 |
| fixed_gate@grapa | 0.27 | 1080.97 | 1.00 | 0.03 | 0.70 | 106.92 |
| fixed_gate@sr | 0.76 | 715.89 | 1.00 | 0.00 | 0.59 | 71.66 |
| fixed_reserve | 0.40 | 1002.12 | 1.00 | 0.00 | 0.58 | 99.05 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.40 | 118.80 |
| full_feedback | 0.29 | 1082.76 | 1.00 | 0.00 | 0.75 | 107.10 |
| paced_gate | 0.17 | 1139.28 | 1.00 | 0.00 | 0.67 | 112.74 |
| paced_gate@grapa | 0.19 | 1139.38 | 1.00 | 0.00 | 0.67 | 112.76 |
| paced_gate@sr | 0.76 | 755.20 | 1.00 | 0.00 | 0.57 | 75.60 |
| uniform_ht | 0.02 | 1195.94 | 0.97 | 0.52 | 0.97 | 119.60 |
| uniform_temporal | 0.29 | 1086.81 | 1.00 | 0.00 | 0.73 | 107.51 |

### family B, transient_harmful_burst, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.05 | 1153.49 | 1.00 | 0.02 | 0.24 | 39.35 |
| fixed_gate | 0.00 | 1200.00 | 0.73 | 0.87 | 0.97 | 39.60 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.73 | 0.87 | 0.97 | 39.60 |
| fixed_gate@sr | 0.03 | 1172.42 | 0.73 | 0.85 | 0.98 | 39.65 |
| fixed_reserve | 0.00 | 1200.00 | 0.99 | 0.35 | 0.96 | 40.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.42 | 39.60 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 1.32 | 39.60 |
| paced_gate | 0.00 | 1200.00 | 1.00 | 0.02 | 0.80 | 39.60 |
| paced_gate@grapa | 0.00 | 1200.00 | 1.00 | 0.02 | 0.81 | 40.00 |
| paced_gate@sr | 0.00 | 1200.00 | 1.00 | 0.02 | 0.81 | 40.00 |
| uniform_ht | 0.00 | 1200.00 | 0.97 | 0.62 | 0.97 | 40.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.99 | 0.28 | 0.96 | 39.60 |

### family B, recurring_bursts, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.06 | 1151.26 | 0.97 | 0.15 | 0.38 | 76.53 |
| fixed_gate | 0.00 | 1200.00 | 0.68 | 0.98 | 1.00 | 80.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.68 | 0.98 | 1.00 | 80.00 |
| fixed_gate@sr | 0.01 | 1189.94 | 0.69 | 0.97 | 0.99 | 79.39 |
| fixed_reserve | 0.01 | 1191.71 | 0.88 | 0.94 | 0.99 | 79.57 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.44 | 80.00 |
| full_feedback | 0.01 | 1197.87 | 1.00 | 0.00 | 1.93 | 79.99 |
| paced_gate | 0.00 | 1200.00 | 0.98 | 0.27 | 0.92 | 80.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.98 | 0.27 | 0.92 | 80.00 |
| paced_gate@sr | 0.01 | 1196.41 | 0.98 | 0.27 | 0.92 | 79.84 |
| uniform_ht | 0.00 | 1200.00 | 0.96 | 0.62 | 0.97 | 80.00 |
| uniform_temporal | 0.01 | 1197.50 | 0.93 | 0.82 | 0.99 | 79.95 |

### family B, gradual_deterioration, r=0.1

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.13 | 946.56 | 0.98 | 0.16 | 0.40 | 72.44 |
| fixed_gate | 0.00 | 999.00 | 0.78 | 0.97 | 0.98 | 78.35 |
| fixed_gate@grapa | 0.00 | 999.00 | 0.78 | 0.97 | 0.98 | 78.35 |
| fixed_gate@sr | 0.03 | 982.74 | 0.78 | 0.96 | 0.99 | 78.35 |
| fixed_reserve | 0.00 | 999.00 | 0.90 | 0.98 | 0.98 | 78.35 |
| front_loaded | 0.00 | 999.00 | 1.00 | 0.00 | 0.43 | 79.15 |
| full_feedback | 0.00 | 999.00 | 1.00 | 0.00 | 1.98 | 79.15 |
| paced_gate | 0.00 | 999.00 | 0.99 | 0.22 | 0.90 | 78.35 |
| paced_gate@grapa | 0.00 | 999.00 | 0.99 | 0.22 | 0.91 | 79.95 |
| paced_gate@sr | 0.01 | 998.99 | 0.99 | 0.22 | 0.91 | 79.95 |
| uniform_ht | 0.01 | 993.19 | 0.97 | 0.57 | 0.97 | 79.37 |
| uniform_temporal | 0.00 | 999.00 | 0.91 | 0.99 | 0.99 | 79.15 |

### family B, nulls, r=0.1

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.00 | 0.03 | 1.00 | 0.26 |
| benign:fixed_gate | 0.00 | 0.99 | 0.68 | 0.99 |
| benign:fixed_gate@grapa | 0.00 | 0.99 | 0.68 | 0.99 |
| benign:fixed_gate@sr | 0.00 | 0.99 | 0.68 | 0.99 |
| benign:fixed_reserve | 0.00 | 1.00 | 0.86 | 1.00 |
| benign:front_loaded | 0.00 | 0.00 | 1.00 | 0.43 |
| benign:full_feedback | 0.00 | 0.00 | 1.00 | 2.39 |
| benign:paced_gate | 0.00 | 0.28 | 0.99 | 0.93 |
| benign:paced_gate@grapa | 0.00 | 0.28 | 0.99 | 0.93 |
| benign:paced_gate@sr | 0.00 | 0.28 | 0.99 | 0.93 |
| benign:uniform_ht | 0.00 | 0.54 | 0.96 | 0.97 |
| benign:uniform_temporal | 0.00 | 1.00 | 0.91 | 1.00 |
| stable:de_cusum_style | 0.01 | 0.00 | 1.00 | 0.07 |
| stable:fixed_gate | 0.02 | 0.16 | 0.99 | 0.73 |
| stable:fixed_gate@grapa | 0.01 | 0.17 | 0.99 | 0.73 |
| stable:fixed_gate@sr | 0.00 | 0.17 | 0.99 | 0.74 |
| stable:fixed_reserve | 0.00 | 0.02 | 1.00 | 0.66 |
| stable:front_loaded | 0.02 | 0.00 | 1.00 | 0.40 |
| stable:full_feedback | 0.02 | 0.00 | 1.00 | 0.79 |
| stable:paced_gate | 0.01 | 0.01 | 1.00 | 0.69 |
| stable:paced_gate@grapa | 0.01 | 0.01 | 1.00 | 0.69 |
| stable:paced_gate@sr | 0.00 | 0.01 | 1.00 | 0.70 |
| stable:uniform_ht | 0.00 | 0.49 | 0.98 | 0.97 |
| stable:uniform_temporal | 0.01 | 0.05 | 1.00 | 0.76 |

### family B, harmful_burst, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.22 | 1132.26 | 1.00 | 0.04 | 0.43 | 113.25 |
| fixed_gate | 0.00 | 1200.00 | 0.90 | 0.98 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.90 | 0.98 | 1.00 | 120.00 |
| fixed_gate@sr | 0.27 | 1054.42 | 0.92 | 0.72 | 0.93 | 105.47 |
| fixed_reserve | 0.03 | 1188.65 | 0.98 | 0.91 | 0.99 | 118.87 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.21 | 120.00 |
| full_feedback | 0.04 | 1192.26 | 1.00 | 0.00 | 1.20 | 119.23 |
| paced_gate | 0.01 | 1198.01 | 1.00 | 0.00 | 0.75 | 119.80 |
| paced_gate@grapa | 0.01 | 1198.73 | 1.00 | 0.00 | 0.75 | 119.87 |
| paced_gate@sr | 0.19 | 1128.92 | 1.00 | 0.00 | 0.72 | 112.91 |
| uniform_ht | 0.04 | 1185.73 | 0.98 | 0.52 | 0.98 | 118.58 |
| uniform_temporal | 0.00 | 1200.00 | 0.97 | 0.95 | 1.00 | 120.00 |

### family B, silent_deterioration, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.44 | 966.34 | 1.00 | 0.00 | 0.05 | 95.48 |
| fixed_gate | 0.28 | 1102.04 | 1.00 | 0.00 | 0.37 | 109.03 |
| fixed_gate@grapa | 0.31 | 1087.32 | 1.00 | 0.00 | 0.37 | 108.76 |
| fixed_gate@sr | 0.79 | 721.86 | 1.00 | 0.00 | 0.31 | 72.26 |
| fixed_reserve | 0.37 | 1029.61 | 1.00 | 0.00 | 0.30 | 101.80 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.20 | 118.80 |
| full_feedback | 0.28 | 1102.04 | 1.00 | 0.00 | 0.37 | 109.03 |
| paced_gate | 0.28 | 1096.36 | 1.00 | 0.00 | 0.37 | 109.66 |
| paced_gate@grapa | 0.31 | 1089.89 | 1.00 | 0.00 | 0.37 | 109.02 |
| paced_gate@sr | 0.79 | 715.04 | 1.00 | 0.00 | 0.31 | 71.58 |
| uniform_ht | 0.07 | 1186.96 | 0.98 | 0.43 | 0.98 | 118.70 |
| uniform_temporal | 0.28 | 1102.04 | 1.00 | 0.00 | 0.37 | 109.03 |

### family B, transient_harmful_burst, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.06 | 1144.63 | 1.00 | 0.00 | 0.12 | 38.65 |
| fixed_gate | 0.01 | 1188.94 | 1.00 | 0.00 | 0.69 | 39.70 |
| fixed_gate@grapa | 0.01 | 1188.95 | 1.00 | 0.00 | 0.69 | 39.70 |
| fixed_gate@sr | 0.09 | 1113.94 | 1.00 | 0.00 | 0.67 | 38.60 |
| fixed_reserve | 0.01 | 1188.85 | 1.00 | 0.00 | 0.63 | 39.69 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.21 | 40.00 |
| full_feedback | 0.01 | 1188.94 | 1.00 | 0.00 | 0.69 | 39.70 |
| paced_gate | 0.01 | 1188.87 | 1.00 | 0.00 | 0.55 | 39.69 |
| paced_gate@grapa | 0.01 | 1188.94 | 1.00 | 0.00 | 0.55 | 39.70 |
| paced_gate@sr | 0.02 | 1181.10 | 1.00 | 0.00 | 0.55 | 39.68 |
| uniform_ht | 0.00 | 1200.00 | 0.98 | 0.59 | 0.98 | 40.00 |
| uniform_temporal | 0.01 | 1188.94 | 1.00 | 0.00 | 0.69 | 39.70 |

### family B, recurring_bursts, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.12 | 1139.50 | 1.00 | 0.00 | 0.27 | 77.10 |
| fixed_gate | 0.02 | 1180.98 | 0.97 | 0.30 | 0.92 | 78.90 |
| fixed_gate@grapa | 0.02 | 1181.71 | 0.97 | 0.30 | 0.92 | 78.97 |
| fixed_gate@sr | 0.14 | 1126.74 | 0.98 | 0.25 | 0.89 | 76.47 |
| fixed_reserve | 0.04 | 1175.04 | 1.00 | 0.05 | 0.86 | 78.71 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 0.22 | 80.00 |
| full_feedback | 0.03 | 1177.98 | 1.00 | 0.00 | 0.94 | 78.80 |
| paced_gate | 0.02 | 1194.08 | 1.00 | 0.00 | 0.69 | 79.67 |
| paced_gate@grapa | 0.02 | 1194.85 | 1.00 | 0.00 | 0.69 | 79.75 |
| paced_gate@sr | 0.05 | 1180.27 | 1.00 | 0.00 | 0.68 | 78.97 |
| uniform_ht | 0.01 | 1188.89 | 0.98 | 0.56 | 0.98 | 79.29 |
| uniform_temporal | 0.02 | 1180.98 | 1.00 | 0.07 | 0.91 | 78.90 |

### family B, gradual_deterioration, r=0.2

| arm | detection | delay | coverage | exhausted | spent_frac | excess_harm |
|---|---|---|---|---|---|---|
| de_cusum_style | 0.14 | 956.47 | 1.00 | 0.01 | 0.25 | 75.74 |
| fixed_gate | 0.00 | 999.00 | 0.97 | 0.58 | 0.96 | 79.95 |
| fixed_gate@grapa | 0.00 | 999.00 | 0.97 | 0.58 | 0.96 | 79.95 |
| fixed_gate@sr | 0.21 | 926.01 | 0.98 | 0.44 | 0.91 | 72.77 |
| fixed_reserve | 0.02 | 993.87 | 1.00 | 0.31 | 0.93 | 79.44 |
| front_loaded | 0.00 | 999.00 | 1.00 | 0.00 | 0.21 | 79.95 |
| full_feedback | 0.02 | 998.12 | 1.00 | 0.00 | 1.01 | 79.86 |
| paced_gate | 0.00 | 999.00 | 1.00 | 0.00 | 0.70 | 79.95 |
| paced_gate@grapa | 0.00 | 999.00 | 1.00 | 0.00 | 0.70 | 79.95 |
| paced_gate@sr | 0.10 | 975.92 | 1.00 | 0.00 | 0.69 | 77.74 |
| uniform_ht | 0.00 | 999.00 | 0.98 | 0.54 | 0.98 | 79.95 |
| uniform_temporal | 0.00 | 999.00 | 0.99 | 0.56 | 0.96 | 79.95 |

### family B, nulls, r=0.2

| arm | false_alarm | exhausted | coverage | spent_frac |
|---|---|---|---|---|
| benign:de_cusum_style | 0.01 | 0.00 | 1.00 | 0.14 |
| benign:fixed_gate | 0.00 | 0.98 | 0.89 | 1.00 |
| benign:fixed_gate@grapa | 0.00 | 0.98 | 0.89 | 1.00 |
| benign:fixed_gate@sr | 0.00 | 0.98 | 0.89 | 1.00 |
| benign:fixed_reserve | 0.00 | 0.91 | 0.97 | 0.99 |
| benign:front_loaded | 0.00 | 0.00 | 1.00 | 0.22 |
| benign:full_feedback | 0.00 | 0.00 | 1.00 | 1.22 |
| benign:paced_gate | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:paced_gate@grapa | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:paced_gate@sr | 0.00 | 0.00 | 1.00 | 0.76 |
| benign:uniform_ht | 0.00 | 0.61 | 0.98 | 0.98 |
| benign:uniform_temporal | 0.00 | 0.96 | 0.97 | 1.00 |
| stable:de_cusum_style | 0.00 | 0.00 | 1.00 | 0.03 |
| stable:fixed_gate | 0.02 | 0.00 | 1.00 | 0.38 |
| stable:fixed_gate@grapa | 0.01 | 0.00 | 1.00 | 0.39 |
| stable:fixed_gate@sr | 0.00 | 0.00 | 1.00 | 0.39 |
| stable:fixed_reserve | 0.01 | 0.00 | 1.00 | 0.33 |
| stable:front_loaded | 0.02 | 0.00 | 1.00 | 0.20 |
| stable:full_feedback | 0.02 | 0.00 | 1.00 | 0.38 |
| stable:paced_gate | 0.01 | 0.00 | 1.00 | 0.38 |
| stable:paced_gate@grapa | 0.01 | 0.00 | 1.00 | 0.38 |
| stable:paced_gate@sr | 0.00 | 0.00 | 1.00 | 0.38 |
| stable:uniform_ht | 0.00 | 0.41 | 0.98 | 0.97 |
| stable:uniform_temporal | 0.02 | 0.00 | 1.00 | 0.38 |

### sweep onset: onset=0.25, rho1=0.41, harm=moderate (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.10 | 1706.46 | 0.84 | 0.53 | 170.66 |
| fixed_gate | 0.02 | 1770.41 | 0.46 | 0.98 | 177.04 |
| fixed_gate@grapa | 0.02 | 1771.03 | 0.46 | 0.98 | 177.10 |
| fixed_gate@sr | 0.04 | 1742.71 | 0.47 | 0.96 | 174.27 |
| fixed_reserve | 0.02 | 1773.93 | 0.84 | 0.98 | 177.39 |
| front_loaded | 0.02 | 1770.41 | 0.46 | 0.98 | 177.04 |
| full_feedback | 0.29 | 1646.76 | 1.00 | 0.00 | 164.70 |
| paced_gate | 0.01 | 1799.46 | 0.95 | 0.85 | 179.95 |
| paced_gate@grapa | 0.01 | 1799.22 | 0.95 | 0.85 | 179.92 |
| paced_gate@sr | 0.14 | 1735.04 | 0.96 | 0.74 | 173.52 |
| uniform_ht | 0.05 | 1769.87 | 0.98 | 0.50 | 176.99 |
| uniform_temporal | 0.01 | 1798.89 | 0.97 | 0.99 | 179.89 |

### sweep onset: onset=0.75, rho1=0.41, harm=moderate (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.02 | 594.15 | 1.00 | 0.02 | 59.42 |
| fixed_gate | 0.00 | 600.00 | 0.85 | 1.00 | 60.00 |
| fixed_gate@grapa | 0.00 | 600.00 | 0.85 | 1.00 | 60.00 |
| fixed_gate@sr | 0.00 | 600.00 | 0.85 | 1.00 | 60.00 |
| fixed_reserve | 0.00 | 600.00 | 0.94 | 1.00 | 60.00 |
| front_loaded | 0.00 | 600.00 | 1.00 | 0.00 | 60.00 |
| full_feedback | 0.00 | 600.00 | 1.00 | 0.00 | 60.00 |
| paced_gate | 0.00 | 600.00 | 1.00 | 0.13 | 60.00 |
| paced_gate@grapa | 0.00 | 600.00 | 1.00 | 0.13 | 60.00 |
| paced_gate@sr | 0.00 | 600.00 | 1.00 | 0.13 | 60.00 |
| uniform_ht | 0.00 | 600.00 | 0.98 | 0.50 | 60.00 |
| uniform_temporal | 0.00 | 600.00 | 0.94 | 1.00 | 60.00 |

### sweep rho1: onset=0.5, rho1=0.12, harm=moderate (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.25 | 1115.24 | 1.00 | 0.00 | 111.55 |
| fixed_gate | 0.03 | 1187.11 | 0.98 | 0.48 | 118.71 |
| fixed_gate@grapa | 0.03 | 1186.02 | 0.98 | 0.48 | 118.60 |
| fixed_gate@sr | 0.53 | 996.40 | 0.99 | 0.19 | 99.69 |
| fixed_reserve | 0.18 | 1147.49 | 1.00 | 0.01 | 114.77 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 120.00 |
| full_feedback | 0.07 | 1183.90 | 1.00 | 0.00 | 118.40 |
| paced_gate | 0.06 | 1190.72 | 1.00 | 0.00 | 119.08 |
| paced_gate@grapa | 0.05 | 1189.85 | 1.00 | 0.00 | 118.99 |
| paced_gate@sr | 0.47 | 1058.53 | 1.00 | 0.00 | 105.90 |
| uniform_ht | 0.00 | 1200.00 | 0.98 | 0.52 | 120.00 |
| uniform_temporal | 0.03 | 1187.11 | 1.00 | 0.40 | 118.71 |

### sweep rho1: onset=0.5, rho1=0.25, harm=moderate (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.20 | 1111.97 | 0.99 | 0.07 | 111.22 |
| fixed_gate | 0.01 | 1190.73 | 0.74 | 0.99 | 119.07 |
| fixed_gate@grapa | 0.01 | 1190.93 | 0.74 | 0.99 | 119.09 |
| fixed_gate@sr | 0.07 | 1147.63 | 0.76 | 0.93 | 114.77 |
| fixed_reserve | 0.02 | 1184.76 | 0.95 | 0.98 | 118.48 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 120.00 |
| full_feedback | 0.06 | 1174.89 | 1.00 | 0.00 | 117.49 |
| paced_gate | 0.00 | 1200.00 | 0.99 | 0.18 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.99 | 0.18 | 120.00 |
| paced_gate@sr | 0.05 | 1182.40 | 1.00 | 0.17 | 118.24 |
| uniform_ht | 0.00 | 1200.00 | 0.97 | 0.55 | 120.00 |
| uniform_temporal | 0.01 | 1194.98 | 0.97 | 0.98 | 119.50 |

### sweep rho1: onset=0.5, rho1=0.6, harm=moderate (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.03 | 1179.20 | 0.93 | 0.48 | 117.92 |
| fixed_gate | 0.00 | 1200.00 | 0.60 | 1.00 | 120.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.60 | 1.00 | 120.00 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.60 | 1.00 | 120.00 |
| fixed_reserve | 0.00 | 1200.00 | 0.80 | 1.00 | 120.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 120.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 120.00 |
| paced_gate | 0.00 | 1200.00 | 0.98 | 0.50 | 120.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.98 | 0.50 | 120.00 |
| paced_gate@sr | 0.01 | 1197.51 | 0.98 | 0.49 | 119.75 |
| uniform_ht | 0.00 | 1200.00 | 0.98 | 0.49 | 120.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.90 | 1.00 | 120.00 |

### sweep harm: onset=0.5, rho1=0.41, harm=strong (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.55 | 884.60 | 0.98 | 0.11 | 177.03 |
| fixed_gate | 0.02 | 1182.79 | 0.65 | 0.98 | 236.56 |
| fixed_gate@grapa | 0.01 | 1191.76 | 0.65 | 0.99 | 238.35 |
| fixed_gate@sr | 0.18 | 1035.72 | 0.71 | 0.82 | 207.18 |
| fixed_reserve | 0.04 | 1168.12 | 0.88 | 0.96 | 233.63 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 240.00 |
| full_feedback | 0.57 | 993.08 | 1.00 | 0.00 | 198.73 |
| paced_gate | 0.01 | 1199.97 | 0.99 | 0.43 | 240.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.99 | 0.43 | 240.00 |
| paced_gate@sr | 0.22 | 1111.89 | 0.99 | 0.33 | 222.42 |
| uniform_ht | 0.05 | 1170.15 | 0.98 | 0.48 | 234.04 |
| uniform_temporal | 0.01 | 1198.32 | 0.94 | 0.99 | 239.67 |

### sweep harm: onset=0.5, rho1=0.41, harm=weak (A, r=0.10)

| arm | detection | delay | coverage | exhausted | excess_harm |
|---|---|---|---|---|---|
| de_cusum_style | 0.04 | 1180.26 | 0.99 | 0.14 | 47.21 |
| fixed_gate | 0.00 | 1200.00 | 0.65 | 1.00 | 48.00 |
| fixed_gate@grapa | 0.00 | 1200.00 | 0.65 | 1.00 | 48.00 |
| fixed_gate@sr | 0.00 | 1200.00 | 0.65 | 1.00 | 48.00 |
| fixed_reserve | 0.00 | 1200.00 | 0.88 | 1.00 | 48.00 |
| front_loaded | 0.00 | 1200.00 | 1.00 | 0.00 | 48.00 |
| full_feedback | 0.00 | 1200.00 | 1.00 | 0.00 | 48.00 |
| paced_gate | 0.00 | 1200.00 | 0.99 | 0.30 | 48.00 |
| paced_gate@grapa | 0.00 | 1200.00 | 0.99 | 0.30 | 48.00 |
| paced_gate@sr | 0.00 | 1200.00 | 0.99 | 0.30 | 48.00 |
| uniform_ht | 0.00 | 1200.00 | 0.98 | 0.56 | 48.00 |
| uniform_temporal | 0.00 | 1200.00 | 0.95 | 1.00 | 48.00 |
