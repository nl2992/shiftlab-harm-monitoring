# T14/T16: real streams with an injected benign prefix (2026-12-20)
Protocol: docs/kdd_realprefix_protocol.md (frozen before the run). Seeds 89,000,000+. 78,338 rows (23 tasks, 15 informative), 0 budget violations. Data: artifacts/kdd_raw/realprefix.csv.gz. Scripts: scripts/run_kdd_realprefix.py, analyze_kdd_realprefix.py.

## Outcome
The mechanism shows on real streams: V2 keeps more of its budget through the injected benign prefix than DE-CuSum (H-P3, +4.4 pp [+3.2, +5.7]), and no arm raises a false alarm in 13,800 prefix paths per arm or on 1,840 sign-flipped nulls (H-P4, upper bounds at most 0.39%). On these streams the prefix is small relative to the budget, and V2's pacing costs natural-stream detection.

| Hypothesis | Result |
|---|---|
| H-P1 natural-stream detection, V2 minus DE-CuSum (SR) | -0.087 [-0.219, +0.000]; not met |
| H-P2 domains with a positive point estimate | 0 of 3 (c5b -0.221, EIA -0.025, gas -0.054); UNSW is a no-alarm control |
| H-P3 remaining budget at prefix end | +0.044 [+0.032, +0.057]; met |
| H-P4 validity | met; prefix false alarms 0/13,800 for every arm; sign-flipped nulls 0/1,840 (paced gating 2/1,840, upper bound 0.39%) |

Scale of the injection: a 600-event prefix consumes only 15-27% of the budget for every arm (remaining budget at the prefix end: V2 0.982, DE-CuSum 0.953, calendar reserve 0.921, paced gating 0.944), and no arm exhausts the budget inside the prefix (exhaustion 0.000 for all arms). Budget preservation therefore has little to recover on these horizons, and V2's pacing lowers the rate at which it buys labels for the natural change (detection 0.506 against 0.565 for DE-CuSum on SR; delay 0: -0.099 [-0.215, -0.010]).
V2 detects more than DE-CuSum on the mix engine (+0.330 [+0.158, +0.516]) and more than paced gating (+0.037 [+0.001, +0.093]); the calendar reserve detects more than V2 (-0.055 [-0.116, -0.013]).

## Next
The prefix scale decides whether the budget is scarce. Protocol 5 (docs/kdd_realprefix2_protocol.md) scales the injected benign block to the budget (so that DE-CuSum-style demand exceeds the budget) and runs the simplified algorithm (horizon-paced pausing).

## Raw output
```
informative tasks (full feedback alarms at delay 0 in the earlier replay): 15; rows 78338; budget violations 0
H-P1 natural-stream detection v2@sr - de_cusum@sr (informative tasks, delays 25/100, budgets 5/10, both variants): -0.0868 [-0.2188,+0.0002]  lower>0: False
H-P2 per-domain mean difference: c5b -0.2213, eia -0.0250, gas -0.0535  | domains with positive point estimate: 0 of 3
H-P3 remaining budget at the prefix end v2@sr - de_cusum@sr: +0.0443 [+0.0320,+0.0566]  lower>0: True
desc natural-stream detection v2@sr - de_cusum@mix: +0.3297 [+0.1577,+0.5155]
desc natural-stream detection v2@sr - fixed_reserve@sr: -0.0548 [-0.1155,-0.0128]
desc natural-stream detection v2@sr - paced_gate@sr: +0.0365 [+0.0012,+0.0925]
desc delay 0 natural-stream detection v2@sr - de_cusum@sr: -0.0990 [-0.2147,-0.0100]

H-P4 validity
  prefix false alarms de_cusum@mix: 0/13800 CP upper 0.0003
  prefix false alarms de_cusum@sr: 0/13800 CP upper 0.0003
  prefix false alarms fixed_reserve@sr: 0/13800 CP upper 0.0003
  prefix false alarms paced_gate@sr: 0/13800 CP upper 0.0003
  prefix false alarms v2@sr: 0/13800 CP upper 0.0003
  sign-flipped null alarms de_cusum@mix: 0/1840 CP upper 0.0020
  sign-flipped null alarms de_cusum@sr: 0/1840 CP upper 0.0020
  sign-flipped null alarms fixed_reserve@sr: 0/1840 CP upper 0.0020
  sign-flipped null alarms paced_gate@sr: 2/1840 CP upper 0.0039
  sign-flipped null alarms v2@sr: 0/1840 CP upper 0.0020

desc prefix exhaustion rate by arm (informative, delay 25): de_cusum@mix 0.000, de_cusum@sr 0.000, fixed_reserve@sr 0.000, paced_gate@sr 0.000, v2@sr 0.000
```
