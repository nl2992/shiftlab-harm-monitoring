# C3 null calibration and leakage audit: protocol (frozen before running)

Question: does the frozen panel keep the ever-alarm probability <= alpha = 0.05 on full-horizon nulls, with >= 5000 independent paths per primary null configuration, including delayed labels and variable tariffs; and are there leaks of oracle or future information?
Streams: family A only (iid arrivals; the conditional null holds, see T1). Family B (clustered) is excluded from validity claims; its marginal-null behaviour is reported in kdd_validity_check_results.md.
Configs (9), n = 2400, n_val = 400, 5000 paths each, seeds 72100000 + 40000*config + path (disjoint from validity 72000000+, ration 72500000+, confirmatory 73000000+):
 0-3 main: {boundary_null, boundary_burst} x r in {0.05, 0.20}, unit tariffs, no delay; 5 arms: v2@sr (frozen candidate), de_cusum@mix, fixed_reserve@sr, paced_gate@sr, uniform_ht@mix.
 4-6 complications on boundary_burst, r = 0.2: fixed delay 25 events; fixed delay 100 events; variable tariffs U[0.5, 2.5]; 3 arms: v2@sr, de_cusum@mix, paced_gate@sr.
 7-8 interior nulls r = 0.10: stable_null (excess .05), benign_burst; 3 arms as above.
Boundary nulls (excess = eps exactly) are the least favourable members of H0 for these arms.
Statistic: ever-alarm (monitor stopped at first alarm) per path. Per arm-config: Clopper-Pearson one-sided upper bound at confidence 1 - 0.05/35 (Bonferroni over the 35 arm-configs, simultaneous). Pass: every simultaneous upper bound <= 0.05. If a bound exceeds 0.05 the arm FAILS calibration and the result is reported as such; insufficient precision is reported as inconclusive, not as success.
Budget audit: spent <= budget for every capped path (0 violations required).
Leakage audit (static + dynamic): tests/test_kdd_monitor.py (oracle fields not read by monitor/policies; every policy past-only under current-event flip; seed-block disjointness listed in docs/kdd_leakage_audit.md).
