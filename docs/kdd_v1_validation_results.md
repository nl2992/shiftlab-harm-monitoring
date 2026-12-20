# V1 reserve-aware gating: validation results (NEGATIVE for V1)

Protocol `kdd_v1_protocol.md` (frozen before running, commit "Freeze V1 validation protocol"). Validation seeds 71000000+1000*cell+rep, 60 reps/cell, 18 cells (families A,B x harmful_burst-strong / benign_burst / stable_null x r 5/10/20%). Per-arm scores: `kdd_v1_validation_grid_scores.csv`. The 200-rep head-to-head stage was NOT run because V1 lost on the grid by a wide margin.

Frozen selection score = detection(harmful) - 0.5 x exhaustion(benign burst) - max(0, FA(nulls) - 0.05). Best of each family:

| family (best config) | mean detection, harmful burst | note |
|---|---|---|
| fixed_reserve@sr f=0.5, release at 0.6 n (calendar) | 0.52 | at r=20%: A 0.95, B 0.95; but exhausts budget in 97% of paths at r=5% (A) and 58% at r=10% |
| de_cusum@mix h=.05 b=.001 boost 1.5 | 0.50 | best at r=5% (A 0.25, B 0.38); no false alarms |
| de_cusum@sr h=.05 b=.002 boost 1.5 | 0.41 | |
| paced_gate@sr | 0.31 | A 0.65 / B 0.77 at r=20% |
| **V1 reserve (best: f=0.2, kappa=2, evidence trigger, no calendar fallback)** | **0.28** | A 0.12 / 0.47 and B 0.27 / 0.72 at r=10% / 20%; exhausts <=10% |

No arm produced a false alarm in any null cell (0 of 60 per cell).

## Reading (decision tree from the roadmap)
- V1 does not beat a plain calendar-released reserve (0.28 vs 0.52) nor DE-CuSum-style pausing (0.50). Per the roadmap: "If a fixed reserve solves most of the problem, retain it as a mandatory strong baseline" and "ties/loses fixed-reserve -> remove complexity". V1's burst+evidence trigger is too conservative: it under-spends and pays in detection, while its benefit (low benign-burst exhaustion: <=10% vs 58-97% for the calendar reserve at low r) is real but is bought with lost detection.
- The calendar reserve (fixed_reserve@sr) is now the mandatory strong baseline. Its weakness is coverage/exhaustion at low budgets (r<=10%), which is the open niche for V2/V3.
- V1 is retained only as an ablation (reserve + burst trigger) and its negative result stays in the paper's record.
