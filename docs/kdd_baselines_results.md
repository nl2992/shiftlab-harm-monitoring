# T11-T13: matched baselines, held-out frontier, simplest algorithm (tracker 3, 2026-12-20)
Protocol: docs/kdd_baselines_protocol.md and docs/kdd_baselines_picks.json (frozen and committed before the held-out run). Development seeds 89,100,000 (20,400 runs), held-out seeds 89,200,000 (50,400 runs, 14 selected configurations, 0 budget violations). Data: artifacts/kdd_raw/baselines_tune.csv.gz, baselines_eval.csv.gz. Scripts: scripts/run_kdd_baselines.py, analyze_kdd_baselines.py, analyze_kdd_baselines_ci.py.

## Outcome
Horizon pacing is the active ingredient, and the simplest algorithm that carries it is DE-CuSum pausing plus horizon pacing. V2's burst trigger and its up/down multipliers add nothing measurable on this frontier.
- H-B1 holds: no other family has a point 0.03-better than V2's best-J point (late detection 0.399, exhaustion 0.072) on both axes.
- H-B2: V2 improves on 4 of the 7 other families (DE-CuSum, DE-CuSum with pending cap, DE-CuSum with reserve, paced gating). The three it does not dominate are the families that carry horizon pacing or a calendar reserve: DE-CuSum with pacing, the trigger-free V2, and the calendar reserve (higher late detection at exhaustion 1.0).
- H-B3 holds: V2 best-J (0.399, 0.072) and trigger-free best-J (0.402, 0.082) differ by 0.003 and 0.010; at matched settings the paired difference is +0.003 [-0.008, +0.014] in late detection (cfg 0 vs 8) and -0.003 [-0.014, +0.009] (cfg 1). The burst trigger is dropped.
- Tuned DE-CuSum (dev best-J, h 0.05, b 0.001, boost 1.5) reaches late detection 0.333 at exhaustion 0.228, so tuning does not close the gap: V2 max-late minus tuned DE-CuSum is +0.137 [+0.116, +0.157] late detection at equal exhaustion (-0.013 [-0.051, +0.023]).
- DE-CuSum plus horizon pacing (de_linpace): cfg 3 (the dev best-J configuration) has late detection 0.543 and exhaustion 0.104; against V2's max-late point it is +0.073 [+0.054, +0.092] in late detection and -0.137 [-0.170, -0.104] in exhaustion; against V2's best-J point it is +0.144 [+0.123, +0.165] in late detection at +0.032 [+0.007, +0.059] exhaustion. cfg 6 exhausts 0.032 less than V2's best-J point at the same late detection (-0.014 [-0.034, +0.005]).

## Frontier points (held-out; late detection pooled over three late scenarios and delays 25/100/200; benign exhaustion pooled over delays)
| family | cfg | late detection | benign exhaustion |
|---|---|---|---|
| de_linpace | 3 | 0.543 | 0.104 |
| de_linpace | 6 | 0.385 | 0.040 |
| v2 | 1 | 0.470 | 0.241 |
| v2 | 8 | 0.399 | 0.072 |
| v2_noburst | 1 | 0.467 | 0.239 |
| v2_noburst | 0 | 0.402 | 0.082 |
| de | 4 | 0.333 | 0.228 |
| de | 8 | 0.279 | 0.419 |
| de_pendcap | 0 | 0.347 | 0.138 |
| de_reserve | 10 | 0.329 | 0.208 |
| de_reserve | 11 | 0.408 | 0.522 |
| paced_gate | 0 | 0.401 | 0.377 |
| fixed_reserve | 10 | 0.590 | 1.000 |
| fixed_reserve | 11 | 0.502 | 1.000 |

## Decision (T13)
The final algorithm is horizon-paced pausing: DE-CuSum-style evidence pausing with the horizon pacing rate q = remaining budget / (events left x recent disagreement mass), no burst trigger, no up/down multipliers (the de_linpace family, dev best-J configuration cfg 3). V2 remains as an equivalent member of the same family. The earlier confirmations (docs/kdd_noninf_results.md, docs/kdd_multiep_results.md) used V2; the simplified algorithm is confirmed on fresh seeds in docs/kdd_protocol4.md.
Scope: family A, strong harm, onset 0.5, budget 10%, constant delays 25/100/200; selection on development seeds, evaluation on held-out seeds.

## Raw output
```
## Held-out frontier points (late detection pooled over 3 late scenarios x delays 25/100/200; benign exhaustion pooled over delays)
       family  cfg   late    exh  viol  pre                                                                              params
           de    4 0.3330 0.2278     0  0.0                                            {"h": 0.05, "b": 0.001, "on_boost": 1.5}
           de    8 0.2793 0.4189     0  0.0                                             {"h": 0.1, "b": 0.001, "on_boost": 1.5}
   de_linpace    6 0.3848 0.0400     0  0.0                                            {"h": 0.05, "b": 0.001, "on_boost": 1.0}
   de_linpace    3 0.5426 0.1044     0  0.0                                            {"h": 0.03, "b": 0.002, "on_boost": 1.0}
   de_pendcap    0 0.3467 0.1378     0  0.0                         {"max_pending": 10, "h": 0.03, "b": 0.002, "on_boost": 1.5}
   de_reserve   10 0.3285 0.2078     0  0.0  {"reserve_frac": 0.5, "release_frac": 0.7, "h": 0.05, "b": 0.001, "on_boost": 1.5}
   de_reserve   11 0.4081 0.5222     0  0.0  {"reserve_frac": 0.5, "release_frac": 0.7, "h": 0.05, "b": 0.002, "on_boost": 1.5}
fixed_reserve   10 0.5904 1.0000     0  0.0                                          {"reserve_frac": 0.7, "release_frac": 0.7}
fixed_reserve   11 0.5015 1.0000     0  0.0                                          {"reserve_frac": 0.7, "release_frac": 0.8}
   paced_gate    0 0.4007 0.3767     0  0.0                                                                                  {}
           v2    8 0.3989 0.0722     0  0.0          {"kappa": 3.0, "up": 2.0, "down": 0.25, "lam": 0.0, "h": 0.05, "b": 0.001}
           v2    1 0.4696 0.2411     0  0.0          {"kappa": 3.0, "up": 1.0, "down": 0.25, "lam": 0.0, "h": 0.05, "b": 0.002}
   v2_noburst    0 0.4019 0.0822     0  0.0 {"kappa": 1000000000.0, "up": 1.0, "down": 0.25, "lam": 0.0, "h": 0.05, "b": 0.001}
   v2_noburst    1 0.4670 0.2389     0  0.0 {"kappa": 1000000000.0, "up": 1.0, "down": 0.25, "lam": 0.0, "h": 0.05, "b": 0.002}

budget violations over all points: 0

## H-B1: is V2 0.03-dominated by any other family's selected point?
  de: points 0.03-better than every V2 point on both axes: none
  de_linpace: points 0.03-better than every V2 point on both axes: none
  de_pendcap: points 0.03-better than every V2 point on both axes: none
  de_reserve: points 0.03-better than every V2 point on both axes: none
  fixed_reserve: points 0.03-better than every V2 point on both axes: none
  paced_gate: points 0.03-better than every V2 point on both axes: none
  v2_noburst: points 0.03-better than every V2 point on both axes: none

## H-B2: families all of whose selected points are weakly dominated by a V2 point (margin 0.03)
  de: True
  de_linpace: False
  de_pendcap: True
  de_reserve: True
  fixed_reserve: False
  paced_gate: True
  v2_noburst: False
  count: 4 of 7 other families

## H-B3: V2 vs v2_noburst, best-J point of each
  v2 best-J (0.399, 0.072); v2_noburst best-J (0.402, 0.082); equivalent within 0.03: True

## Paired intervals
de_linpace cfg3 - v2 cfg8 (v2 best-J): late +0.144 [+0.123,+0.165] (n=2700)  exhaustion +0.032 [+0.007,+0.059] (n=900)
de_linpace cfg3 - v2 cfg1 (v2 max-late): late +0.073 [+0.054,+0.092] (n=2700)  exhaustion -0.137 [-0.170,-0.104] (n=900)
v2_noburst cfg0 - v2 cfg8: late +0.003 [-0.008,+0.014] (n=2700)  exhaustion +0.010 [-0.002,+0.022] (n=900)
v2_noburst cfg1 - v2 cfg1: late -0.003 [-0.014,+0.009] (n=2700)  exhaustion -0.002 [-0.020,+0.014] (n=900)
de cfg4 - v2 cfg1: late -0.137 [-0.157,-0.116] (n=2700)  exhaustion -0.013 [-0.051,+0.023] (n=900)
de_linpace cfg6 - v2 cfg8: late -0.014 [-0.034,+0.005] (n=2700)  exhaustion -0.032 [-0.051,-0.014] (n=900)
paced_gate - v2 cfg8: late +0.002 [-0.017,+0.021] (n=2700)  exhaustion +0.304 [+0.270,+0.339] (n=900)
fixed_reserve cfg10 - v2 cfg1: late +0.121 [+0.101,+0.140] (n=2700)  exhaustion +0.759 [+0.730,+0.786] (n=900)
```

## Correction (2026-12-22): horizon-boundary re-run (tracker 5, P0.3)
Tuning (seeds 89.1M, 20,400 rows) and held-out evaluation (89.2M, 50,400 rows) were re-run with the horizon fix in force; 0 budget violations. The frozen selection rule picked the same configurations for seven of eight families; V2's picks changed from cfgs {1, 8} to {0, 1} (old picks: docs/kdd_baselines_picks_prefix.json). Exhaustion is unchanged everywhere; later-episode detection falls by 0-3 points.
| point | previous late / exh | corrected |
|---|---|---|
| HPP (DE + horizon pacing, cfg 3) | 0.543 / 0.104 | 0.516 / 0.104 |
| HPP cfg 6 | 0.385 / 0.040 | 0.367 / 0.040 |
| V2 cfg 1 | 0.470 / 0.241 | 0.441 / 0.241 |
| V2 best-J | cfg 8: 0.399 / 0.072 | cfg 0: 0.386 / 0.072 |
| DE tuned (cfg 4) | 0.333 / 0.228 | 0.329 / 0.228 |
| paced gating | 0.401 / 0.377 | 0.397 / 0.377 |
| calendar reserve (cfg 10) | 0.590 / 1.000 | 0.588 / 1.000 |
Paired comparisons (docs/kdd_baselines_ci_raw.txt): HPP cfg 3 minus V2 max-late +0.074 [+0.056, +0.093] late, -0.137 exhaustion (previously +0.073 / -0.137); HPP cfg 3 minus V2 best-J +0.130 late; v2_noburst minus V2 cfg 0 -0.009 [-0.019, +0.003] late. H-B1 (no point 0.03-better on both axes), H-B2 (4 of 7 families dominated) and H-B3 (trigger equivalent within 0.03) are unchanged. Data: artifacts/kdd_raw/baselines_{tune,eval}.csv.gz (replaced). Figures not yet regenerated (P2.5).
