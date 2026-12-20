# Protocol 8, synthetic panel: accelerated arm against hpp (91M seeds; 54,000 arm-paths; 0 budget violations; 0 alarms at or after the horizon)
Raw output `docs/kdd_accel_confirm_raw.txt`; archive `artifacts/kdd_raw/accel_confirm_synth.csv.gz`; script `scripts/analyze_kdd_accel_confirm.py`. The real-stream panel of protocol 8 is still running and is not reported here.

| frozen gate | family A | family C | verdict |
|---|---|---|---|
| H-A1 later-episode detection, accel minus hpp (lower bound > -0.03) | -0.008 [-0.020, +0.004] | -0.011 [-0.025, +0.003] | met |
| H-A2 single-episode detection (lower > -0.03) | +0.018 [+0.003, +0.033] | +0.003 [-0.018, +0.024] | met |
| H-A2 first episode, harm_recover_harm | +0.023 [+0.015, +0.033] | +0.028 [+0.015, +0.043] | met |
| H-A2 benign_then_harm detection | -0.018 [-0.041, +0.005] | -0.023 [-0.057, +0.008] | lower bound below -0.03 |
| H-A3 benign exhaustion at 10% (upper < +0.05) | +0.043 [+0.023, +0.063] | +0.058 [+0.027, +0.089] | upper bound above +0.05 |
| H-A4 false alarms | 1/4,800 pre-onset, 0/800 null | 0/2,400, 0/400 | met (1 pre-onset alarm in A) |
| H-A6 later-episode detection, accel minus de (lower > 0) | +0.099 [+0.084, +0.115] | +0.083 [+0.064, +0.102] | met |

Remaining budget at onset is 4.4 points lower than hpp's on both families. Decision rule of the protocol: H-A3 and the benign_then_harm bound are not met, so hpp stays the proposed method. The accelerated arm is reported as a variant that raises single-episode and first-episode detection (+1.8 and +2.3 points on A) at the price of 4.3 to 5.8 points more benign exhaustion and 4.4 points less budget at onset; it keeps a +9.9 / +8.3 point later-episode advantage over DE-CuSum.
