# UNSW-NB15 results (registered protocol `docs/unsw_protocol.md`)

Alt seeds 70000000-99 (100 replicates per task x budget x arm), null seeds 70100000-399 (400 per cell). No retuning, no change of thinning or tasks.

| Endpoint | Outcome |
|---|---|
| Full feedback | **Never alarms** in any of the 5 tasks (23,199 events each). |
| X1 (calibration) | Pass, **weakly informative**: 0 false alarms in 400 replicates in each of 20 cells (CP upper 0.92%). |
| X2 (detection no worse than uniform) | **Vacuous**: full feedback never alarms, so there is nothing to detect. |
| X3 (silent where full feedback is silent) | Pass, trivially: 0 alarms in all 3 budgets x 5 tasks x 2 arms (100 replicates each). |

Label use: gated 72-253 labels per stream; uniform 1,146 / 2,295 / 4,611 at budgets 0.05 / 0.10 / 0.20. That is roughly 5 to 60 times fewer labels, because disagreement is only 0.3-1.1% of events.

Reading: on UNSW-NB15 under this protocol the deployed model never accrues detectable excess cost over the refit reference, so this study cannot say anything about detection. It shows gating is label-cheap and raises no false alarms here. It is not evidence that gating detects harm in network-intrusion data. Raw outputs: `docs/unsw_alt_summary.csv`, `docs/unsw_null_summary.csv`. Null coins and signs use independent streams (`[seed,0]`, `[seed,1]`).
