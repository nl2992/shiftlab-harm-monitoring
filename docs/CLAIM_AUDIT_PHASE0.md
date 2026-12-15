# Phase 0 claim audit (2026-12-15)

Headline numbers checked against their source records on branch `research/harm-monitoring-8of10`.

| Claim | Manuscript | Source record | Status |
| --- | --- | --- | --- |
| 7.20x growth (95% 6.88-7.55), r=0.20, paced gated HT vs correctly bounded uniform | abstract, contributions | docs/gated_monitor_comparison_results.md:15 | registered, matches |
| 7.77x CPU replication (7.38-8.20) | sections_3_to_6 | docs/gated_monitor_cpu_replication.md:11 | matches |
| 12.8/11.5/9.5/5.1x vs uniform HT, no proxy | abstract, sections_3_to_6, appendix | docs/uniform_ht_followup_results.md:11 | exploratory (protocol says so); manuscript labels it exploratory |
| 15 of 20 cells within 15% of q/r | not in .tex as a count | docs/gain_vs_disagreement_results.md:36, confirm_results.md:34 | matches |
| Second generator: 11 of 16 within 15% | - | docs/second_generator_results.md:22 | matches |
| 28 of 32 alarm-time claims (3/4 delay, 25/28 non-detection) | - | docs/alarm_time_prediction_results.md:7 | matches; mostly non-detection claims, so a weak predictor of delay |

Findings:
- The 7.20x comparator is uniform with a wider support bound, so part of it is bound inflation, not gating. The abstract already says this. Workstream 2 makes uniform HT without proxy the confirmatory comparator.
- The 5.1x figure is exploratory and on CPU-replication streams; it must not be promoted to a headline before confirmation.
- Not yet checked: 100/100 discordant wins, EIA 68/68, pacing numbers. Those belong in the Phase 6 claim register.
