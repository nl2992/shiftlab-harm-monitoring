# Protocol 30 scope (draft, not frozen): powered real-stream detection study

Goal: a task-level paired detection interval for HPP minus DE-CuSum that is tight enough to include or exclude zero, on real streams with real benign model updates. Nothing here is run or frozen; the freeze list at the end must be committed before any reported run.

## What the current evidence allows
- 13 eligible tasks (Protocol 29 G): per-task detection difference mean +0.069, sd 0.195. Half-width of the 95% task-level interval is about 1.96 * 0.195 / sqrt(k) = 0.106 at k = 13.
- The interval width is set by the number of tasks. A threefold increase in paths per task (Protocol 28 B) left it unchanged.

## Power (normal approximation, true effect +0.069, sd 0.195)
| tasks k | half-width | power to exclude zero |
|---|---|---|
| 13 | 0.106 | about 25% |
| 30 | 0.070 | about 50% |
| 50 | 0.054 | about 70% |
| 63 | 0.048 | about 79% |

If the true effect is smaller, power is lower. EIA tasks in Protocol 29 averaged about +0.04 (MIDA -0.017, MIDW +0.217, MISO -0.042, PJM -0.008), so an EIA-heavy panel may give less than the table suggests. The study should be planned as a precise estimate, not as a guaranteed exclusion of zero.

## Task sources (all downloaded or pre-approved)
1. EIA balancing authorities: 63 eligible regions already in `outputs/eia_forecast/facts.json` (six used so far: US48, PJM, MIDA, MIDW, MISO, TEX). Cheapest route to 50+ tasks. Natural benign update: forecast-model refit; natural change at the stream's own change point. Risk: one domain, strongly correlated regions, so report family-weighted and task-weighted intervals and a cluster bootstrap over regional groups.
2. UNSW-NB15: nine attack-type tasks (`outputs/unsw/facts.json`), flow rates 0.3% to 1.1%, low disagreement rate, likely mostly ineligible; test eligibility outcome-free first.
3. Remaining OpenML tasks already built (airlines DELAY/ONTIME, kdd99, creditcard, bank NO, eeg C2): add if they pass the same outcome-free eligibility rule.
4. Gas sensor batch 3 (excluded earlier) and a second Criteo window if label timing can be used.

## Design
- Same arms and engine as Protocol 29: hpp, DE-CuSum-style, calendar reserve; SR engine, hard cap, drain, delays 25 and 100, budgets 5% and 10%; benign update followed by the stream's own change (Protocol 27 pools); fresh seeds from 99,995,000.
- Eligibility, fixed in advance and independent of arm outcomes: informative = full-feedback alarm at delay 0; benign window disagreement rate at least the Protocol 29 threshold; at most one pool per task.
- Primary outcome: task-weighted paired detection difference, 95% task-level bootstrap; secondary: family-weighted, budget left at the change, pre-onset alarms, budget violations (must be 0).
- Real label timing: not available for these streams; delays stay imposed. Say so in the paper. Criteo remains the only stream with recorded timing (negative, -0.031).

## Gates (to freeze)
- H1: task-weighted detection difference interval excludes zero and the point estimate is at least +0.03.
- H2: budget left at the change positive on at least 90% of tasks.
- H3: zero hard-budget violations.
- H4: no more than 1% pre-onset alarms in benign phase per arm.
Report as met or not met; do not move after results.

## Cost estimate
At 13 tasks the Protocol 29 G run took 16,560 runs; 60 tasks with the same arms is about 75,000 runs, several hours on this machine with 3 to 4 workers. The slow step is building EIA pools and fitting refit models, not the monitors.

## Freeze list before running
1. Task list and eligibility rule, written from outcome-free facts only.
2. Pool construction per source (U1 to U3 definitions).
3. Seeds, paths per cell, arms, gates above.
4. Analysis script and bootstrap spec (task-level, family-weighted, cluster over regional groups).

## Decision for the owner
Run it with EIA as the bulk (about 50 to 63 tasks), accepting that it may land near zero? Or add a second domain first? Recommendation: run it; either outcome is reported as measured.
