# KDD development benchmark run (R1) — frozen before running

Purpose: map the panel on DEVELOPMENT seeds only (block 70000000-70099999); nothing here is confirmatory and no claim is made from it. Used to choose designs/hyperparameters for V1-V3 on validation seeds later.
Design (subset of docs/kdd_protocol.md Exp A/B, limited as registered):
- families A, B; scenarios: all 7; n=2400, n_val=400, rho0=0.08, rho1=0.41, onset 50%, harm moderate (excess 0.2), transient/recurring duration 400, period 600, ramp 600.
- extra onset sweep (25%, 75%) and post-rate sweep (0.12, 0.25, 0.60) and harm sweep (weak, strong) only for `harmful_burst`, family A, budget 0.10.
- budgets r in {0.05, 0.10, 0.20}; unit tariffs (A), variable tariffs (B).
- 100 paired replications per cell; seed = 70000000 + 1000*cell_index + rep; every arm sees the identical stream.
- arms: uniform_ht, fixed_gate, paced_gate, front_loaded, uniform_temporal, fixed_reserve, de_cusum_style, fixed_gate@grapa, paced_gate@grapa, fixed_gate@sr, paced_gate@sr, full_feedback (uncapped reference). alpha=0.05, eps=0.1. de_cusum_style defaults (h=0.05, b=0.001, boost 2, scale 20) are untuned.
- per path: alarm index, detected (alarm >= onset), false alarm (alarm before onset, or any alarm in null scenarios), censored delay (alarm-onset, else n-onset), exhausted, coverage (stop/n if budget exhausted before horizon else 1), spent, cumulative excess harm before alarm/horizon end (sum of max(e_t - eps, 0)).
Outputs: outputs/kdd_dev/paths.csv (gitignored), docs/kdd_dev_benchmark_summary.csv and docs/kdd_dev_benchmark_results.md. Negative results kept.
