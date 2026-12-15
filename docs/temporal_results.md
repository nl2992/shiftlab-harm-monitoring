# Serial dependence, burst patterns, onset timing, delays: results

Protocol `temporal_protocol.md` (frozen at 3012f7a, one amendment before any test-seed run); runner `scripts/run_temporal.py`
(800092e). Seeds as in the protocol (A 67000000-199, B 67100000-199, C 67300000-199, pilot 67200000-99, null 67400000-67401999).
Summary tables: `temporal_A_summary.csv`, `temporal_B_summary.csv`, `temporal_C_summary.csv`, `temporal_null_summary.csv`,
`temporal_delay_report.csv`. Dependence sits on the disagreement process only; features and outcomes given disagreement are
independent. This does not test autoregressive features.

## Pre-stated criteria

| Criterion | Result | Met |
|---|---|---|
| T1 calibration: upper 95% bound <= 0.05 in 12 null cells x 2 arms | max 1.90% (sparse, phi 0.9, gated: 26 of 2000); all others <= 0.65% | yes |
| T2 growth predictor: held-out-stake ratio within 20% of predicted in >= 80% of cells at budget 0.10, per phi | phi 0: 3 of 3; phi 0.5: 3 of 3; **phi 0.9: 1 of 3** | **no at phi 0.9** |
| T3 detection: lower 95% bound of paired difference > 0 at the sparse regime, every phi, both budgets | lower bounds 0.35 to 0.54 | yes |
| T7 delay: buffer alarm index equals immediate alarm index and wall-clock gap matches the prefix formula, never negative | 109 of 109 alarms for each of the 5 delay regimes | yes |

## T2 failure under strong clustering
With lag-1 disagreement autocorrelation 0.9 the held-out-stake ratio falls well below the i.i.d. prediction:
sparse r = 0.10: 6.9 against 10.1 (-32%); low r = 0.10: 4.8 against 10.2 (-53%); sparse r = 0.05: 8.5 against 18.3 (-54%);
low r = 0.05: 2.7 against 10.9 (-75%). Medium regime is within 3% at r = 0.10. At phi 0 and 0.5 the predictor holds
at r = 0.10 (errors -4% to +12%, one -15%). So the q/r result is a statement about i.i.d. disagreement; under strong clustering the growth
advantage is smaller than q/r predicts. No correction is fitted. Candidate mechanisms (not tested here): clustered
disagreements shrink the effective number of independent labels, and the 200-event pacing window reacts to bursts (the gated
arm spends 82 labels against 114 for uniform at sparse, r = 0.05, phi 0.9, i.e. it underspends the budget it was given).
At phi 0 and r = 0.05 the medium-regime ratio is 11.2 against a predicted 4.0 and at phi 0.5 it is 9.7; that cell's uniform
growth is near zero, so the ratio is unstable and is not read as support.

## T3 and T4: detection under dependence (stable harm, sparse regime)
Detection gain (gated minus uniform) at r = 0.05: +0.585 (phi 0), +0.500 (0.5), +0.405 (0.9). At r = 0.10: +0.590, +0.595, +0.450.
Gated detection falls with clustering; uniform stays near zero. At low disagreement the gain at r = 0.10 is +0.42, +0.42, +0.31.
At the medium regime the gain is within 0.05 at all phi and its lower bound is at or below zero in two cells (phi 0.5 r = 0.05 and r = 0.10; phi 0.9
r = 0.10). The advantage persists under dependence in the sparse and low regimes but shrinks.
Pre-onset alarms in the alternative streams rise slightly with clustering for gated (up to 2 of 200 at sparse, phi 0.9, r = 0.10), under the 5% level.
The T1 null shows the same pattern: 26 of 2000 (1.3%) for gated at sparse, phi 0.9, against 3 for uniform. Still inside the bound, but the monitor's
conservativeness shrinks as disagreement clusters.

## T5 burst and gradual patterns (harmful adaptation): inconclusive
With disagreement tripled (excess 0.15, 1.5x epsilon), neither arm detects: detection is at most 3% in every cell, difference within
-0.015 to +0.025, lower bounds at or below zero except one (burst, phi 0.9, sparse, r = 0.10: +0.025, lower +0.010; 3 pre-onset alarms in gated
there). Growth ratios are only usable at phi 0, burst: 3.4, 3.8, 6.7, 6.4 against predicted 3.7, 3.7, 6.7, 6.7 (fits). Gradual and phi 0.9 cells
have non-positive or near-zero uniform growth and give ratios from -75 to +5; they are not interpretable. This is a power problem: the
harm is too small to detect within the horizon at these budgets, so this experiment does not show whether gating keeps its advantage when
disagreement itself rises. A stronger-harm version is the obvious follow-up and is not claimed here.

## T6 onset timing (sparse, stable harm)
Detection falls steeply with later onset because the post-onset window shrinks (onset 1400 / 2000 / 2600 = 800 / 1200 / ... of the monitored events
remaining; here monitored events start at 800). At phi 0, r = 0.05: gated 0.78 / 0.095 / 0.00, uniform 0.00 / 0.00 / 0.00. At phi 0.9,
r = 0.10: gated 0.645 / 0.315 / 0.085 against uniform 0.11 / 0.025 / 0.005. Gated is ahead wherever either arm detects anything; at onset 2600 and
phi 0 or 0.5 nothing is detected by either.

## T7 delayed feedback
Because pacing and bounds use no label values, delay changes only when increments are released. Over 109 alarms (phi 0.9; sparse and low;
r = 0.05): event index of the alarm is unchanged and wall-clock minus event gap matches `max(0, max_j (j + d_j) - i)` exactly in every case,
never negative. Median wall-clock gaps: 0 (immediate), 3 (fixed 3), 12 (fixed 12), 4 (uniform 0-6; max 6), 43 (bursty 90% 3 / 10% 60; max 60);
maximum pending labels 0, 3, 12, 6, 10. Random and short fixed delays cost a few events; the bursty regime costs a median of 43, because one
long-delayed label blocks the contiguous prefix. This validates the buffer against the closed-form reference; it does not extend to delays that depend on label
values or decisions.

## Conditional-tree outcome
- T1 passes: no halt. T3 passes at every phi. T2 fails at phi 0.9: report the dependence level where the growth advantage drops below q/r
  and restrict the q/r claim to weakly dependent disagreement. T5 is inconclusive for lack of power and is not a finding about adaptation.
