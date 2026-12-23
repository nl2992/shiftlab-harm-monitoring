# Protocol 15 results: real-stream panel (P1.6)
Panel: 32 tasks in five families (sensor 8, network 8, energy 8, transport/ecology 4, finance 4); 17 informative (full-feedback replay alarms): sensor 6, network 0, energy 8, transport/ecology 2, finance 1. Prefix panel 19,200 runs, chronological panel 49,056 runs (seeds 98.8M+, delays 25/100 and 0, budgets 5/10%), 0 budget violations. Full output: `kdd_realworld_raw.txt`; script `scripts/analyze_kdd_p15.py`; archives `artifacts/kdd_raw/p15_{prefix,chron}.csv.gz`.

| quantity (HPP minus DE-CuSum) | informative, family-weighted | informative, task-weighted |
|---|---|---|
| remaining budget at prefix end | +0.390 [+0.387,+0.392] | +0.389 [+0.386,+0.392] |
| detection after injected prefix | +0.111 [-0.021,+0.219] | +0.052 [-0.089,+0.200] |
| detection, chronological, delays 25/100 | +0.002 [-0.061,+0.052] | +0.001 [-0.104,+0.080] |
| detection, chronological, delay 0 | -0.018 [-0.068,0] | -0.033 [-0.110,0] |
All 32 tasks: prefix detection +0.035 [-0.040,+0.093] (family-weighted); budget +0.390.
Per family (prefix, informative): sensor +0.086, energy -0.016, transport/ecology +0.125, finance +0.250; leaving out any one family keeps the family-weighted estimate between +0.065 and +0.154. Mean detection rate: HPP 0.441, DE 0.413, reserve 0.418. DE exhausts its budget at some point in 8.1% of prefix runs, reserve 3.2%, HPP 0%.
Validity: 0/5,120 prefix pre-natural false alarms per arm (Clopper-Pearson upper 0.0007); 0/14,400 chronological; sign-flipped nulls 0/1,280 (prefix) and 1/1,920 (HPP, DE; 0/1,920 reserve), upper bound 0.0029.
Decision tree: prefix panel, informative family-weighted lower bound -0.021 > -0.03: non-inferiority plus budget preservation. Chronological panel: parity in detection (+0.002) with budget preservation. Paper text and Table 5 updated to these numbers (`27514dd`); fig_real.pdf regenerates in P2.5.
