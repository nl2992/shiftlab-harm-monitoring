# T17: budget-scaled prefix on real streams, horizon-paced pausing (2026-12-20)
Protocol: docs/kdd_realprefix2_protocol.md (frozen before the run). Seeds 89,500,000+. 19,320 rows (23 tasks, 15 informative, 3 arms), 0 budget violations. Data: artifacts/kdd_raw/realprefix2.csv.gz. Scripts: scripts/run_kdd_realprefix2.py, analyze_kdd_realprefix2.py.

## Outcome
On real streams with a budget-scaled benign prefix, horizon-paced pausing keeps 39 pp more of its budget at the prefix end than DE-CuSum (+0.389 [+0.388, +0.390]; +53 pp at a 5% budget, +24 pp at 10%), and its natural-stream detection is level with DE-CuSum overall (hpp 0.803 against 0.779 for DE-CuSum and 0.800 for the calendar reserve; paired difference +0.024). Per domain, detection is higher in EIA (+0.122) and gas sensors (+0.056), and lower in the OpenML domain (-0.164), where one task drives the result. H-Q2 and H-Q4 are met. H-Q1 (non-inferiority at -0.03) has a task-level interval of [-0.133, +0.135], too wide to settle at 15 tasks.

| Hypothesis | Result |
|---|---|
| H-Q1 detection hpp minus DE-CuSum (15 tasks, delays 25/100, budgets 5/10%) | +0.024 [-0.133, +0.135]; non-inferiority bound not met by the interval |
| H-Q2 remaining budget at prefix end | +0.389 [+0.388, +0.390]; met |
| H-Q3 domains with a positive point estimate | 2 of 3 (EIA +0.122, gas +0.056; c5b -0.164) |
| H-Q4 validity | met: 0/5,520 prefix false alarms and 0/920 sign-flipped-null alarms for every arm (upper bounds 0.07% and 0.40%) |

Per task (full table in docs/kdd_realprefix2_tasks_raw.txt): detection is higher on 6 of 15 tasks (covertype CLS2, EIA MIDA/MISO/PJM, gas 4 and 5; +0.03 to +0.25), within 0.01 on 7 tasks, and lower on 2: EIA TEX by 0.006 and electricity UP by 0.906 (hpp 0.056, DE-CuSum 0.963). The electricity UP task accounts for the OpenML domain's difference and for the width of the pooled interval; the median task difference is 0.000.
Detection by delay and budget (descriptive): at a 5% budget +0.107 [-0.088, +0.268], at 10% -0.059 [-0.178, +0.000]; at delay 0 -0.055 [-0.147, -0.002]. Against the calendar reserve: +0.003 [-0.002, +0.011].
No arm exhausts the budget inside the prefix at this scale (DE-CuSum keeps 0.69 of its budget, horizon-paced pausing 0.95, calendar reserve 0.55 at the 10% level).

## Overlap audit and scope (stated once)
Gas Sensor, UNSW and the EIA archive are also evaluation data of concurrent sibling studies; Electricity and Forest cover are not. The prefix is injected (imposed) and delays are imposed, because none of the domains records label-availability times; the natural streams are replayed in chronological order, with each task one chronological block. Three domains are informative, so domain-level statements rest on three clusters.

## Raw output
```
informative tasks 15; rows 19320; budget violations 0
H-Q1 natural-stream detection hpp - de_cusum: +0.0238 [-0.1325,+0.1346]  lower>-0.03: False  lower>0: False
H-Q3 per-domain: c5b -0.1641, eia +0.1219, gas +0.0563 | positive domains 2 of 3
H-Q2 remaining budget at prefix end hpp - de_cusum: +0.3891 [+0.3877,+0.3904]  lower>0: True
desc budget 0.05: detection +0.1067 [-0.0875,+0.2683]; remaining +0.5336 [+0.5322,+0.5349]
desc budget 0.1: detection -0.0592 [-0.1775,+0.0000]; remaining +0.2445 [+0.2432,+0.2459]
desc delay 0 detection -0.0550 [-0.1467,-0.0017]
desc detection hpp - fixed_reserve +0.0029 [-0.0017,+0.0113]
desc prefix exhaustion rate (informative, delay 25): de_cusum@sr 0.000, fixed_reserve@sr 0.000, hpp@sr 0.000
desc mean detection rate by arm: de_cusum@sr 0.779, fixed_reserve@sr 0.800, hpp@sr 0.803
H-Q4 validity
  prefix false alarms de_cusum@sr: 0/5520 CP upper 0.0007
  prefix false alarms fixed_reserve@sr: 0/5520 CP upper 0.0007
  prefix false alarms hpp@sr: 0/5520 CP upper 0.0007
  sign-flipped null alarms de_cusum@sr: 0/920 CP upper 0.0040
  sign-flipped null alarms fixed_reserve@sr: 0/920 CP upper 0.0040
  sign-flipped null alarms hpp@sr: 0/920 CP upper 0.0040
```
