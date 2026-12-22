# Non-inferiority confirmation: results (tracker 3, T04/T05, 2026-12-20; horizon-corrected re-run 2026-12-22 below)
Protocol: docs/kdd_noninf_protocol.md (frozen before the run; margin 0.03). Seeds 86,000,000 (fresh). Data: artifacts/kdd_raw/noninf.csv.gz (368,000 paths: panel A 208,000, panel C 160,000). Script: scripts/analyze_kdd_noninf.py.

## Outcome
All five pre-registered hypotheses hold.
| hypothesis | result |
|---|---|
| H-N1 detection non-inferiority (delays 25/100/200), panel A | V2 - DE-CuSum +0.0008 [-0.0041, +0.0058]; lower bound > -0.03 |
| H-N2 delay 0, panel A | +0.0056 [-0.0023, +0.0138] |
| H-N3 benign-burst exhaustion, 10% budget, delays 25-200, panel A | -0.277 [-0.293, -0.262]; per delay -0.357, -0.228, -0.247 |
| H-N4 validity | 0 hard-budget violations in 368,000 paths; stable_null false alarms 0/4800 (A) and 0/3200 (C) per arm, CP upper 0.0008 and 0.0012 |
| H-N5 replication on family C (conditional null holds) | detection +0.0142 [+0.0082, +0.0203] (delays 25-200), +0.0273 at delay 0; exhaustion -0.337 [-0.354, -0.321] |


## Correction (2026-12-22): horizon-boundary re-run (tracker 5, P0.3)
Same protocol, cells, arms and seeds (86,000,000+); only the horizon fix of U02 is in force (labels revealed at or after the horizon are not released, so no post-horizon alarm counts as a detection). 368,000 paths, 0 hard-budget violations, 0/4,800 (A) and 0/3,200 (C) null false alarms per arm. Delay-0 results and all exhaustion results are unchanged; detection at delay > 0 falls by an amount that grows with delay. Cells 1-95 ran before the random-delay `last_r` fix (P0.2) and cells 96-184 after it; the fix does not touch fixed-delay or zero-delay paths (audited in docs/kdd_delay_bookkeeping_audit.md), so the two parts are the same estimator.
| hypothesis | previous | corrected |
|---|---|---|
| H-N1 detection, A, delays 25/100/200 | +0.0008 [-0.0041, +0.0058] | **-0.0062 [-0.0110, -0.0013]**; per delay -0.0015, -0.0056, -0.0115; still non-inferior at -0.03 |
| H-N2 delay 0, A | +0.0056 [-0.0023, +0.0138] | unchanged |
| H-N3 exhaustion, A | -0.277 [-0.293, -0.262] | unchanged |
| H-N5 detection, C, delays 25-200 | +0.0142 [+0.0082, +0.0203] | **+0.0067 [+0.0008, +0.0128]**; delay 0 +0.0273 unchanged; per delay +0.0306, -0.0021, -0.0083 |
| H-N5 exhaustion, C | -0.337 [-0.354, -0.321] | unchanged |
Descriptive mechanism contrasts: V2 - v2_nopause +0.030 [+0.023, +0.036] A, +0.005 [-0.002, +0.012] C; V2 - de_pa +0.029 A, +0.028 C. Reading: all five hypotheses still hold, but "level detection" becomes "within one point": V2 is about 0.6 points below DE on family A (half-width 0.005, lower bound far above -0.03) and 0.7 points above on family C. Raw output: docs/kdd_noninf_results_raw.txt (regenerated); data: artifacts/kdd_raw/noninf.csv.gz (replaced; the pre-fix archive is in git history).

## Reading
V2 matches DE-CuSum's end-of-horizon detection within a margin one tenth as wide as the 0.03 bound allows (CI half-width about 0.005), and lowers benign-burst exhaustion by 28 pp on family A and 34 pp on family C. The reduction exceeds the roadmap's 10 pp target by a wide margin. On family C, V2's detection is also slightly higher (+1.4 pp). The earlier post-hoc reading is now a confirmed result on two generator families.
Mechanism contrasts (descriptive): V2 - v2_nopause detection +0.024 on A and -0.003 on C; V2 - de_pa +0.039 on A and +0.037 on C.
Scope: end-of-horizon detection in the single-harmful-episode setting; timeliness is in docs/kdd_latency_results.md (V2 mean detection time +67 events); remaining budget through the horizon is measured in the multi-episode run (docs/kdd_protocol3.md, rem_at_onset).

## Raw output
```

## Panel A  (rows 208000, budget violations 0)
H-N1 delays 25/100/200: V2-de detection +0.0008 [-0.0041,+0.0058]  non-inferior at -0.03: True
H-N2 delay 0: V2-de detection +0.0056 [-0.0023,+0.0138]  non-inferior at -0.03: True
   delay 0: +0.0056 [-0.0025,+0.0133]
   delay 25: +0.0013 [-0.0083,+0.0106]
   delay 100: +0.0010 [-0.0071,+0.0096]
   delay 200: +0.0002 [-0.0079,+0.0083]
H-N3 benign exhaustion 10% budget, delays 25-200: V2-de -0.2772 [-0.2925,-0.2619]  no worse (<+0.03): True
   delay 25: -0.3567 [-0.3842,-0.3292]
   delay 100: -0.2283 [-0.2542,-0.2033]
   delay 200: -0.2467 [-0.2725,-0.2208]
stable_null false alarm de: 0/4800 CP upper 0.0008
stable_null false alarm de_pa: 0/4800 CP upper 0.0008
stable_null false alarm full_feedback: 0/4800 CP upper 0.0008
stable_null false alarm v2: 0/4800 CP upper 0.0008
stable_null false alarm v2_nopause: 0/4800 CP upper 0.0008
descriptive V2-v2_nopause detection +0.0237 [+0.0172,+0.0301]
descriptive V2-de_pa detection +0.0387 [+0.0315,+0.0459]

## Panel C  (rows 160000, budget violations 0)
H-N1 delays 25/100/200: V2-de detection +0.0142 [+0.0082,+0.0203]  non-inferior at -0.03: True
H-N2 delay 0: V2-de detection +0.0273 [+0.0181,+0.0365]  non-inferior at -0.03: True
   delay 0: +0.0273 [+0.0181,+0.0365]
   delay 25: +0.0333 [+0.0221,+0.0444]
   delay 100: +0.0033 [-0.0069,+0.0138]
   delay 200: +0.0060 [-0.0037,+0.0158]
H-N3 benign exhaustion 10% budget, delays 25-200: V2-de -0.3372 [-0.3536,-0.3208]  no worse (<+0.03): True
   delay 25: -0.4758 [-0.5050,-0.4467]
   delay 100: -0.2567 [-0.2850,-0.2292]
   delay 200: -0.2792 [-0.3067,-0.2517]
stable_null false alarm de: 0/3200 CP upper 0.0012
stable_null false alarm de_pa: 0/3200 CP upper 0.0012
stable_null false alarm full_feedback: 0/3200 CP upper 0.0012
stable_null false alarm v2: 0/3200 CP upper 0.0012
stable_null false alarm v2_nopause: 0/3200 CP upper 0.0012
descriptive V2-v2_nopause detection -0.0026 [-0.0093,+0.0041]
descriptive V2-de_pa detection +0.0374 [+0.0299,+0.0450]```
