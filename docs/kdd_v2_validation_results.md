# V2 validation results (NEGATIVE against the strongest comparator)

Protocol `kdd_v2_protocol.md` (frozen before running). Grid (32 configs, 60 reps/cell, seeds 71600000+) in `kdd_v2_validation_grid_scores.csv`; best by the frozen score was k=3, up=1.5, down=0.5, lam=0, (h,b)=(0.05,0.002). Head-to-head (200 reps/cell, seeds 71800000+) below.

**Verdict.** The frozen proceed-criterion (V2 beats the best tuned baseline with paired lower CI bound > 0) FAILS: DE-CuSum-style pausing with the original stake-mixture engine scores 0.425 against V2's 0.341 (difference -0.085, CI [-0.118, -0.048]). V2 does beat V1 (+0.10), the calendar reserve (+0.29, which wastes the budget on benign bursts, 88% exhaustion) and paced gating on the score, and ties/edges DE-CuSum on the SR engine (+0.027), but a fixed reserve has higher raw detection at r=20% (0.88/0.92 vs 0.67/0.74) and DE-CuSum@mix has higher detection at r=5% (0.20/0.30 vs 0.03/0.07). Note that V2's design inherits DE-CuSum's pausing, so it cannot claim novelty over that mechanism. V2 remains an ablation; per the algorithm-selection tree we proceed to V3 only to test whether evidence-growth-optimal allocation adds something the heuristics lack.

# Head-to-head on validation seeds

Candidate: `v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002`. Frozen score = detection(harmful) - 0.5 exhaustion(benign) - max(0, FA - 0.05); 200 paired reps/cell; paired bootstrap (2000) over reps.

| arm | score | detection | benign exhaustion | FA | candidate minus arm (95% CI) |
|---|---|---|---|---|---|
| **v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002** | 0.341 | 0.388 | 0.093 | 0.000 | - |
| fixed_reserve@sr|f=0.5|rel=0.6 | 0.048 | 0.488 | 0.881 | 0.000 | +0.293 [+0.265, +0.321] |
| de_cusum@mix|h=0.05|b=0.001|boost=1.5 | 0.425 | 0.459 | 0.068 | 0.005 | -0.085 [-0.118, -0.048] |
| de_cusum@sr|h=0.05|b=0.002|boost=1.5 | 0.313 | 0.387 | 0.147 | 0.000 | +0.027 [+0.008, +0.048] |
| paced_gate@sr | 0.067 | 0.278 | 0.422 | 0.000 | +0.274 [+0.244, +0.304] |
| v1|f=0.2|k=2.0|ev=1|fb=1.0 | 0.240 | 0.242 | 0.005 | 0.000 | +0.101 [+0.072, +0.130] |

## Detection (harmful burst) by family and budget

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 |
|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002 | 0.03 | 0.34 | 0.67 | 0.07 | 0.48 | 0.74 |
| fixed_reserve@sr|f=0.5|rel=0.6 | 0.06 | 0.41 | 0.88 | 0.15 | 0.53 | 0.92 |
| de_cusum@mix|h=0.05|b=0.001|boost=1.5 | 0.20 | 0.47 | 0.54 | 0.30 | 0.57 | 0.67 |
| de_cusum@sr|h=0.05|b=0.002|boost=1.5 | 0.01 | 0.37 | 0.68 | 0.06 | 0.47 | 0.73 |
| paced_gate@sr | 0.01 | 0.12 | 0.54 | 0.02 | 0.26 | 0.72 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0 | 0.00 | 0.04 | 0.42 | 0.01 | 0.30 | 0.68 |

## Budget exhaustion on benign burst by family and budget

| arm | A r=0.05 | A r=0.1 | A r=0.2 | B r=0.05 | B r=0.1 | B r=0.2 |
|---|---|---|---|---|---|---|
| v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002 | 0.20 | 0.05 | 0.00 | 0.24 | 0.07 | 0.00 |
| fixed_reserve@sr|f=0.5|rel=0.6 | 1.00 | 1.00 | 0.71 | 1.00 | 1.00 | 0.57 |
| de_cusum@mix|h=0.05|b=0.001|boost=1.5 | 0.15 | 0.06 | 0.00 | 0.14 | 0.06 | 0.00 |
| de_cusum@sr|h=0.05|b=0.002|boost=1.5 | 0.31 | 0.12 | 0.00 | 0.34 | 0.10 | 0.01 |
| paced_gate@sr | 0.93 | 0.40 | 0.00 | 0.93 | 0.28 | 0.00 |
| v1|f=0.2|k=2.0|ev=1|fb=1.0 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 | 0.01 |
