# Protocol 5 (T17): budget-scaled benign prefix on real streams, horizon-paced pausing. Frozen BEFORE the run: 2026-12-20

Protocol docs/kdd_realprefix_protocol.md used a fixed 600-event prefix, which is small against real horizons (every arm kept at least 92% of its budget). This protocol scales the injected block to each stream: one benign burst (disagreement rate 0.41, zero excess, prices from the validation segment) of length ceil(0.10 * n_natural / 0.41) events, so that the burst carries about a 10%-of-horizon label demand. The natural stream follows. One scale, fixed here, no tuning.

Tasks, imposed delays {0, 25, 100}, budgets {5%, 10%} of mean price times the full horizon, hard cap, drain, SR engine: as in docs/kdd_realdelay_protocol.md. Arms: hpp@sr (horizon-paced pausing, h 0.03, b 0.002, on_boost 1.0: the T13 configuration), de_cusum@sr (as before), fixed_reserve@sr (descriptive). 40 reps per task (seeds 89,500,000 + 1000*task_index + rep); null: sign-flipped natural costs with the same prefix, 20 reps per task at delay 25. Informative tasks are the 15 whose full-feedback replay alarmed (protocol 3 list).

## Hypotheses (unit: informative tasks; cluster bootstrap over tasks then reps, 10,000 resamples, seed 1; delays 25/100, both budgets)
H-Q1 (primary): natural-stream detection hpp@sr minus de_cusum@sr: lower bound > -0.03 (non-inferiority at the frozen margin); the point estimate and interval are reported with the effect size.
H-Q2 (benefit): remaining budget at the prefix end, hpp minus de_cusum: lower bound > 0.
H-Q3 (breadth): number of domains (of gas, eia, c5b) with a positive point estimate for H-Q1's difference is reported; benefit is claimed in a domain when its point estimate is positive and the pooled H-Q1 holds.
H-Q4 (validity): budget violations exactly 0; prefix false alarms and sign-flipped null alarms with Clopper-Pearson upper bound <= 5% per arm.
Descriptive: delay 0, 5% and 10% budgets separately, hpp minus fixed_reserve.

## Decision
H-Q1 and H-Q2 met and H-Q4 met: the real-data section reports budget preservation at preserved detection on real streams. Otherwise the real-data section reports the measured values as they are and states the scope (imposed prefix, three informative domains). No rule is changed after the data are seen.
