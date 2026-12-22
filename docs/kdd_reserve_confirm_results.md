# Protocol 13 results: protected-reserve acceleration, fresh-seed confirmation (tracker 5 / P1.4; 2026-12-22)
Protocol docs/kdd_reserve_confirm_protocol.md (frozen before the run); arm res_t0.01_m4 (thr 0.01, mult 4, reserve 0.5 B (1 - t/n), declared maximum tariff). Synthetic panel: 54,000 rows, seeds 94,000,000+, 0 budget violations, 0 alarms at or after the horizon. Raw output docs/kdd_reserve_confirm_raw.txt; archive artifacts/kdd_raw/reserve_confirm_synth.csv.gz; script scripts/analyze_kdd_accel_confirm.py.

| hypothesis | family A | family C | met |
|---|---|---|---|
| H-A1 later-episode detection, accel - hpp (lower > -0.03) | -0.0064 [-0.0156, +0.0031] | +0.0056 [-0.0067, +0.0183] | yes / yes |
| H-A2 single-episode detection | +0.0156 [0.0000, +0.0311] | +0.0167 [-0.0022, +0.0356] | yes / yes |
| H-A2 benign_then_harm detection | -0.0075 [-0.0258, +0.0108] | -0.0050 [-0.0333, +0.0233] | yes / **no** (lower -0.0333) |
| H-A2 first episode (harm_recover_harm) | +0.0158 [+0.0092, +0.0233] | +0.0300 [+0.0150, +0.0467] | yes / yes |
| H-A3 benign exhaustion at 10% (upper < +0.05) | +0.0067 [-0.0100, +0.0233] | +0.0289 [+0.0089, **+0.0511**] | yes / **no** |
| H-A4 false alarms | 0 / 4,800, 0 / 800 | 1 / 2,400 (hpp also 1), 0 / 400 | yes |
| H-A6 later detection, accel - de | +0.1256 [+0.1094, +0.1417] | +0.1033 [+0.0850, +0.1222] | yes |

Remaining budget at onset is 0.012-0.015 lower than hpp's (both families).

## Decision (frozen rule)
H-A3 fails on family C (upper bound +0.0511 against +0.05) and H-A2 on benign_then_harm fails its bound (-0.0333 against -0.03). The decision rule requires H-A1, H-A3, H-A4 and H-A5 jointly; H-A3 is not met, so the gate is not moved: **hpp stays the proposed method; protected-reserve acceleration is descriptive and this direction ends for KDD.** What the evidence supports: the protected reserve fixes the dev-stage first-episode cost (first-episode detection +0.016 / +0.030 against hpp) and keeps late-episode detection and exhaustion within about 3 points of hpp, but it does not improve the later-episode detection that matters (-0.006 / +0.006) and the exhaustion margin on family C is outside the gate. The real-stream panel (same seeds block 94,500,000) is running for the record and is reported separately; it cannot change the decision.
