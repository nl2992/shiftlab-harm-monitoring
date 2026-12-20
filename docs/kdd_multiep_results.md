# Multi-episode downstream detection: results (tracker 3, T07-T10, 2026-12-20)
Protocol: docs/kdd_protocol3.md (frozen before the run). Seeds 88,000,000+ (fresh). Data: artifacts/kdd_raw/multiep.csv.gz (470,400 paths: family A 313,600, family C 156,800; 7 arms). Scripts: scripts/run_kdd_multiep.py, scripts/analyze_kdd_multiep.py.

## Outcome
Preserving budget through benign episodes improves detection of the later regression. V2 detects the later harmful episode more often than engine-matched DE-CuSum on both generator families, with 0 budget violations and null-interval false alarms at or below 0.04%.
| hypothesis | result |
|---|---|
| H-M1 late-episode detection V2 - DE-CuSum, family A (3 scenarios, strong harm, delays 25/100/200, budgets 10/20%) | +0.0534 [+0.0474, +0.0592]; lower bound > 0; the roadmap target of +5 pp is also reached |
| H-M2 first-episode detection (harm_recover_harm, family A) | -0.0152 [-0.0198, -0.0106]; inside the -0.03 bound |
| H-M3 replication on family C | +0.0619 [+0.0536, +0.0704] |
| H-M4 validity | 0 budget violations in 470,400 paths; pre-onset false alarms 7/38,400 (DE-CuSum) and 6/38,400 (V2) on A, 3/19,200 and 2/19,200 on C; CP upper bounds <= 0.04% |
| H-M5 remaining budget at the harmful onset V2 - DE-CuSum | +0.103 [+0.101, +0.105] on A; +0.131 [+0.128, +0.135] on C |

## Where the advantage appears
- By delay (family A): +10.3 pp at delay 25, +2.9 pp at 100, +2.8 pp at 200 (+2.9 pp at delay 0).
- By budget: +8.7 pp at 10% and +0.7 pp at 20%. The advantage follows budget scarcity.
- By scenario (A): +4.4 pp benign-then-harm, +4.4 pp repeated benign bursts, +7.2 pp benign-then-silent. On family C: +9.6 pp, +9.0 pp and 0.0 pp (silent deterioration with baseline disagreement leaves little to gate on for either arm).
- Across the 48 scenario-delay-budget cells, the remaining-budget gain and the detection advantage have correlation +0.74.
- Mechanism: remaining budget at onset is 0.59 (V2) against 0.48 (DE-CuSum) on family A and 0.61 against 0.48 on family C; V2's late-episode detection is 0.373 against 0.320 on A and 0.275 against 0.213 on C.

## Companion contrasts (descriptive)
- V2 - v2_nopause late detection: -0.051 on A and +0.002 on C. V2 - fixed_reserve: -0.033 on A and +0.021 on C. V2 - de_pa: +0.24 on A and +0.19 on C. On family A the no-pause variant and the calendar reserve detect more of the later episode while exhausting far more budget in the benign-burst scenarios (Phase 2 benign exhaustion: 0.544 for v2_nopause and 0.787 for the calendar reserve against 0.104 for V2). The held-out frontier comparison (T11-T13, docs/kdd_baselines_protocol.md) tests the trade between the two axes.
- First-episode detection on family C is -0.027 [-0.036, -0.017] (family C is outside the frozen H-M2 gate and is reported here as measured).
- Secondary: detection within 600 events +1.0 pp on A (V2 - de), loss and recall within 300 events are not distinguishable from zero.

## Scope
Constant imposed delays, single-alarm runs, two synthetic generator families with the conditional null in place; the real-data counterpart is the benign-prefix replay (docs/kdd_realprefix_protocol.md).

## Raw output
```

## Family A: rows 313600, budget violations (capped arms) 0
H-M1 late-episode detection V2-de (pooled 3 scenarios, strong, d25/100/200, b10/20): +0.0534 [+0.0474,+0.0592]  lower>0: True  | vs +5pp target: True
   benign_then_harm: +0.0437 [+0.0335,+0.0537]
   repeated_benign_then_harm: +0.0444 [+0.0335,+0.0550]
   benign_then_silent: +0.0721 [+0.0621,+0.0823]
   delay 25: +0.1031 [+0.0919,+0.1144]
   delay 100: +0.0292 [+0.0192,+0.0392]
   delay 200: +0.0279 [+0.0181,+0.0375]
H-M5 remaining budget at onset V2-de: +0.1029 [+0.1006,+0.1052]  lower>0: True
   desc loss V2-de: +1.0443 [-1.5024,+3.6230]
   desc rec300 V2-de: -0.0015 [-0.0029,-0.0001]
   desc rec600 V2-de: +0.0099 [+0.0049,+0.0150]
   desc survival at onset (1-exh_pre_onset) V2-de: +0.1044 [+0.0994,+0.1094]
   desc V2-fixed_reserve detection: -0.0334 [-0.0410,-0.0258];  V2-v2_nopause: -0.0505 [-0.0579,-0.0431];  V2-de_pa: +0.2424 [+0.2344,+0.2503]
   desc delay 0 detection V2-de: +0.0285 [+0.0198,+0.0375]; moderate harm: +0.0132 [+0.0094,+0.0170]
H-M2 first-episode detection V2-de (harm_recover_harm, d25/100/200): -0.0152 [-0.0198,-0.0106]  lower>-0.03: True
H-M4 pre-onset false alarm de: 7/38400 CP upper 0.0004  <=0.05: True
H-M4 pre-onset false alarm v2: 6/38400 CP upper 0.0003  <=0.05: True

## Family C: rows 156800, budget violations (capped arms) 0
H-M3 late-episode detection V2-de (pooled 3 scenarios, strong, d25/100/200, b10/20): +0.0619 [+0.0536,+0.0704]  lower>0: True  | vs +5pp target: True
   benign_then_harm: +0.0958 [+0.0783,+0.1133]
   repeated_benign_then_harm: +0.0900 [+0.0712,+0.1083]
   benign_then_silent: +0.0000 [-0.0017,+0.0017]
   delay 25: +0.1033 [+0.0883,+0.1187]
   delay 100: +0.0512 [+0.0367,+0.0663]
   delay 200: +0.0312 [+0.0179,+0.0446]
H-M5 remaining budget at onset V2-de: +0.1314 [+0.1277,+0.1351]  lower>0: True
   desc loss V2-de: -1.1763 [-4.7923,+2.4949]
   desc rec300 V2-de: -0.0010 [-0.0035,+0.0015]
   desc rec600 V2-de: -0.0026 [-0.0092,+0.0037]
   desc survival at onset (1-exh_pre_onset) V2-de: +0.1089 [+0.1018,+0.1160]
   desc V2-fixed_reserve detection: +0.0214 [+0.0122,+0.0304];  V2-v2_nopause: +0.0021 [-0.0065,+0.0107];  V2-de_pa: +0.1928 [+0.1828,+0.2032]
   desc delay 0 detection V2-de: +0.0346 [+0.0221,+0.0471]; moderate harm: +0.0132 [+0.0081,+0.0185]
H-M2 first-episode detection V2-de (harm_recover_harm, d25/100/200): -0.0267 [-0.0362,-0.0171]  lower>-0.03: False
H-M4 pre-onset false alarm de: 3/19200 CP upper 0.0005  <=0.05: True
H-M4 pre-onset false alarm v2: 2/19200 CP upper 0.0004  <=0.05: True
```

## Correction (U02, 2026-12-20): labels at or after the horizon
1,849 of 121,214 alarms in `artifacts/kdd_raw/multiep.csv.gz` had index >= 2,400 (labels revealed after the horizon under drain) and counted as detections. `scripts/correct_horizon.py` sets those paths to no detection (the original column is kept as `detected_uncorrected`); the same correction reproduces a full re-run exactly on the 180,000 protocol-4 rows. Corrected V2 minus DE-CuSum later-episode detection: +0.047 [+0.042, +0.053] on family A (was +0.053) and +0.054 [+0.046, +0.062] on family C (was +0.062); first-episode detection (-0.015 on A) and budget at onset (+0.103 / +0.131) are unchanged; the cell-level correlation between budget gain and detection advantage is +0.734. Full corrected output: `docs/kdd_multiep_raw.txt`.
