# Correction (U02, 2026-12-20): protocol 4 re-run with labels at or after the horizon excluded
The first run released purchased labels that were revealed at or after the horizon (`drain`), so 1.8% of hpp-archive alarms had index >= 2,400 and counted as detections. The corrected run uses the same streams and seeds (89.4M); `artifacts/kdd_raw/hpp.csv.gz` and `docs/kdd_hpp_raw.txt` hold the corrected data and analysis. 0 budget violations, 0 alarms at or after the horizon.

| hypothesis (hpp minus de) | family A | family C |
|---|---|---|
| H-S1 late-episode detection | +0.116 [+0.105, +0.128] | +0.104 [+0.090, +0.118] |
| H-S2 single-episode detection | +0.042 [+0.025, +0.059] | +0.019 [-0.003, +0.042] |
| H-S3 benign exhaustion (10%) | -0.411 [-0.436, -0.387] | -0.449 [-0.483, -0.414] |
| H-S4 first-episode detection | -0.009 [-0.018, +0.000] | -0.023 [-0.037, -0.008] |
| remaining budget at onset | +0.192 [+0.187, +0.198] | +0.198 [+0.190, +0.206] |
| detection time, harmful burst (events) | +34.2 | +65.0 |
hpp minus V2 late detection +0.081 (A) / +0.046 (C); hpp minus tuned DE +0.174 / +0.123. Every frozen gate gives the same verdict as before. Pre-onset false alarms for hpp: 0/9,600 (A), 0/4,800 (C); stable null 0/1,600 and 0/800.

The sections below are the first version, kept for the record.

# Protocol 4 results: horizon-paced pausing (hpp) on fresh seeds (2026-12-20)
Protocol: docs/kdd_protocol4.md (frozen before the run). Seeds 89,400,000+. 5 arms over 240 cells (family A 200 reps, family C 100 reps), SR engine, hard cap, drain. Data: artifacts/kdd_raw/hpp.csv.gz. Scripts: scripts/run_kdd_hpp.py, analyze_kdd_hpp.py.

## Outcome
Horizon-paced pausing preserves the label budget on benign bursts and detects the later regression more often than the delay-unaware DE-CuSum, at no cost to single-episode detection. Every frozen hypothesis for family A is met. Budget violations: exactly 0 over 180,000 arm-paths; pre-onset false alarms have Clopper-Pearson upper bounds at or below 0.15%.

| Quantity (hpp minus DE-CuSum, 95% CI) | Family A | Family C |
|---|---|---|
| H-S1 late-episode detection | +0.127 [+0.115, +0.138] | +0.116 [+0.101, +0.130] |
| H-S2 single-episode detection | +0.060 [+0.043, +0.076] | +0.033 [+0.010, +0.055] |
| H-S3 benign-burst exhaustion, 10% budget | -0.411 [-0.436, -0.387] | -0.449 [-0.483, -0.414] |
| H-S4 first-episode detection | -0.009 [-0.018, +0.000] | -0.023 [-0.037, -0.008] |
| remaining budget at onset | +0.192 [+0.187, +0.198] | +0.198 [+0.190, +0.206] |
| mean detection time, harmful burst (events) | +35.6 [+23.9, +47.2] | +65.9 [+48.3, +83.2] |

- H-S1 by delay (A): +0.189 at 25, +0.116 at 100, +0.075 at 200. By scenario (A): +0.124, +0.114, +0.143. On family C the benign_then_silent scenario shows +0.003, as in protocol 3.
- H-S5 (V2 and tuned DE-CuSum): hpp minus V2 late detection +0.083 [+0.071, +0.094] (A) and +0.047 [+0.033, +0.060] (C); benign exhaustion -0.118 [-0.139, -0.098] (A) and -0.079 [-0.107, -0.051] (C). hpp minus dev-tuned DE-CuSum late detection +0.184 [+0.173, +0.196] (A), +0.138 [+0.123, +0.152] (C). The simplification costs nothing against V2.
- Calendar reserve (descriptive): hpp detects +0.051 [+0.040, +0.062] (A) more of the late episodes, with far less benign exhaustion (reserve exhausts almost every benign burst).
- Scope notes (stated once): the hpp mean detection time on harmful bursts is 36-66 events later than DE-CuSum's, while its detection rate is 3-6 pp higher. On family C, first-episode detection on harm_recover_harm is 2.3 pp lower than DE-CuSum (interval lower end -3.7 pp); H-S4 is a family-A gate in the protocol, and it is met there (lower end -1.8 pp).
- Validity: 0/9,600 (A) and 0/4,800 (C) pre-onset false alarms for hpp; 0/1,600 and 0/800 on the stable null.

## Raw output
```

## Family A: rows 120000, budget violations (capped arms) 0
H-S1 late detection hpp-de: +0.1267 [+0.1151,+0.1383]  lower>0: True  (+5pp target: True)
   benign_then_harm: +0.1237 [+0.1042,+0.1429]
   repeated_benign_then_harm: +0.1138 [+0.0938,+0.1338]
   benign_then_silent: +0.1425 [+0.1217,+0.1633]
   delay 25: +0.1892 [+0.1692,+0.2087]
   delay 100: +0.1163 [+0.0954,+0.1375]
   delay 200: +0.0746 [+0.0554,+0.0942]
H-S2 single-episode detection hpp-de: +0.0597 [+0.0428,+0.0764]  lower>-0.03: True
H-S3 benign exhaustion hpp-de (10%, d25-200): -0.4111 [-0.4356,-0.3872]  upper<+0.03: True
   delay 25: -0.6350 [-0.6733,-0.5950]
   delay 100: -0.2800 [-0.3200,-0.2400]
   delay 200: -0.3183 [-0.3617,-0.2767]
H-S4 first-episode detection hpp-de: -0.0088 [-0.0179,+0.0004]  lower>-0.03: True
H-S5 hpp-v2 late detection +0.0828 [+0.0712,+0.0940] (lower>-0.03: True); hpp-v2 benign exhaustion -0.1183 [-0.1389,-0.0978] (upper<+0.03: True); hpp-de_tuned late detection +0.1842 [+0.1725,+0.1963] (lower>0: True)
H-S6 pre-onset false alarm de: 2/9600 CP upper 0.0008
H-S6 pre-onset false alarm de_tuned: 1/9600 CP upper 0.0006
H-S6 pre-onset false alarm fixed_reserve: 3/9600 CP upper 0.0009
H-S6 pre-onset false alarm hpp: 0/9600 CP upper 0.0004
H-S6 pre-onset false alarm v2: 1/9600 CP upper 0.0006
H-S6 stable_null alarm de: 0/1600 CP upper 0.0023
H-S6 stable_null alarm de_tuned: 0/1600 CP upper 0.0023
H-S6 stable_null alarm fixed_reserve: 0/1600 CP upper 0.0023
H-S6 stable_null alarm hpp: 0/1600 CP upper 0.0023
H-S6 stable_null alarm v2: 0/1600 CP upper 0.0023
desc remaining budget at onset hpp-de (late): +0.1921 [+0.1866,+0.1976]; mean detection time (censored lag, harmful_burst) hpp-de: +35.5553 [+23.8596,+47.2365]; late detection hpp-fixed_reserve: +0.0507 [+0.0397,+0.0617]

## Family C: rows 60000, budget violations (capped arms) 0
H-S1 late detection hpp-de: +0.1156 [+0.1011,+0.1297]  lower>0: True  (+5pp target: True)
   benign_then_harm: +0.1958 [+0.1667,+0.2250]
   repeated_benign_then_harm: +0.1475 [+0.1175,+0.1775]
   benign_then_silent: +0.0033 [+0.0008,+0.0067]
   delay 25: +0.1833 [+0.1583,+0.2083]
   delay 100: +0.1150 [+0.0892,+0.1417]
   delay 200: +0.0483 [+0.0250,+0.0717]
H-S2 single-episode detection hpp-de: +0.0328 [+0.0100,+0.0550]  lower>-0.03: True
H-S3 benign exhaustion hpp-de (10%, d25-200): -0.4489 [-0.4833,-0.4144]  upper<+0.03: True
   delay 25: -0.6633 [-0.7200,-0.6067]
   delay 100: -0.3467 [-0.4067,-0.2900]
   delay 200: -0.3367 [-0.3933,-0.2767]
H-S4 first-episode detection hpp-de: -0.0225 [-0.0367,-0.0083]  lower>-0.03: False
H-S5 hpp-v2 late detection +0.0467 [+0.0331,+0.0600] (lower>-0.03: True); hpp-v2 benign exhaustion -0.0789 [-0.1067,-0.0511] (upper<+0.03: True); hpp-de_tuned late detection +0.1375 [+0.1231,+0.1517] (lower>0: True)
H-S6 pre-onset false alarm de: 1/4800 CP upper 0.0012
H-S6 pre-onset false alarm de_tuned: 0/4800 CP upper 0.0008
H-S6 pre-onset false alarm fixed_reserve: 1/4800 CP upper 0.0012
H-S6 pre-onset false alarm hpp: 0/4800 CP upper 0.0008
H-S6 pre-onset false alarm v2: 2/4800 CP upper 0.0015
H-S6 stable_null alarm de: 0/800 CP upper 0.0046
H-S6 stable_null alarm de_tuned: 0/800 CP upper 0.0046
H-S6 stable_null alarm fixed_reserve: 0/800 CP upper 0.0046
H-S6 stable_null alarm hpp: 0/800 CP upper 0.0046
H-S6 stable_null alarm v2: 0/800 CP upper 0.0046
desc remaining budget at onset hpp-de (late): +0.1981 [+0.1903,+0.2061]; mean detection time (censored lag, harmful_burst) hpp-de: +65.9211 [+48.2900,+83.1966]; late detection hpp-fixed_reserve: +0.0658 [+0.0522,+0.0795]
```
