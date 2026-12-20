# Protocol 10 results: regime map (160 cells x 40 reps x 4 arms, seeds 95M; 0 budget violations, 0 pre-onset alarms)
Archive `artifacts/kdd_raw/regime.csv.gz`; per-cell table `docs/kdd_regime_cells.csv`; figure `papers/kdd2027/fig_regime.pdf`.

**Summary.** Three regimes appear, each at stated factor levels.
- **Preservation matters (5 cells, benign demand 2x the budget):** greedy DE-CuSum exhausts before onset in 33-55% of paths (remaining budget 0.03-0.14 at onset against 0.73-0.77 for hpp). hpp detects in 3 of these cells (0.175 against 0.000) and keeps capacity in the other 2.
- **hpp ahead without depletion (26 cells, 19 of them at the 1,200-event harm):** mean detection 0.379 against 0.251 for DE-CuSum, from lower spending on the benign burst and a larger remaining budget at onset (0.80 against 0.65).
- **Rationing (16 cells; harm of 240 to 600 events, benign demand up to 0.25x budget, budgets 5-20%):** hpp detects 0.135 against 0.248 for DE-CuSum. The evidence-triggered acceleration restores 13 of the 16 (0.263); 3 cells (delay 100, harm 240-600) stay below DE-CuSum.
- **Equal (25 cells)** and **unresolvable (88 cells; every arm below 0.05, mostly the 120-event harm and the 2.5% budget)** make up the rest. A harm of 120 events is out of reach for all four arms at these delays.


```
rows 25600; budget violations 0; pre-onset alarms 0

## Cells per label (160 cells)
label
unresolvable                                     88
hpp ahead, no depletion                          26
equal                                            25
hpp under-acquires, acceleration fixes           13
hpp preserves                                     3
hpp under-acquires, acceleration does not fix     3
hpp preserves, no detection gain                  2

## Where each label occurs (share of cells at each factor level)

by budget:
label   equal  hpp ahead, no depletion  hpp preserves  hpp preserves, no detection gain  hpp under-acquires, acceleration does not fix  hpp under-acquires, acceleration fixes  unresolvable
budget                                                                                                                                                                                      
0.025       0                        1              0                                 0                                              0                                       0            39
0.050      10                        3              1                                 1                                              0                                       3            22
0.100       7                        9              2                                 1                                              1                                       6            14
0.200       8                       13              0                                 0                                              2                                       4            13

by demand:
label   equal  hpp ahead, no depletion  hpp preserves  hpp preserves, no detection gain  hpp under-acquires, acceleration does not fix  hpp under-acquires, acceleration fixes  unresolvable
demand                                                                                                                                                                                      
0.00        4                        7              0                                 0                                              2                                       3            16
0.25        4                        6              0                                 0                                              1                                       5            16
0.50        8                        3              0                                 0                                              0                                       3            18
1.00        7                        5              0                                 0                                              0                                       1            19
2.00        2                        5              3                                 2                                              0                                       1            19

by duration:
label     equal  hpp ahead, no depletion  hpp preserves  hpp preserves, no detection gain  hpp under-acquires, acceleration does not fix  hpp under-acquires, acceleration fixes  unresolvable
duration                                                                                                                                                                                      
120           0                        0              0                                 0                                              0                                       0            40
240           7                        4              1                                 0                                              2                                       0            26
600           9                        3              0                                 2                                              1                                      12            13
1200          9                       19              2                                 0                                              0                                       1             9

by delay:
label  equal  hpp ahead, no depletion  hpp preserves  hpp preserves, no detection gain  hpp under-acquires, acceleration does not fix  hpp under-acquires, acceleration fixes  unresolvable
delay                                                                                                                                                                                      
25        16                       13              3                                 1                                              0                                       5            42
100        9                       13              0                                 1                                              3                                       8            46

## Mean detection by label (hpp, de, hpp_accel, fixed_reserve)
                                               hpp_det  de_det  hpp_accel_det  fixed_reserve_det  de_exh_pre  hpp_exh_pre  de_rem  hpp_rem
label                                                                                                                                     
equal                                            0.156   0.148          0.197              0.155       0.010          0.0   0.583    0.790
hpp ahead, no depletion                          0.379   0.251          0.372              0.323       0.015          0.0   0.645    0.802
hpp preserves                                    0.175   0.000          0.142              0.075       0.550          0.0   0.034    0.730
hpp preserves, no detection gain                 0.000   0.000          0.100              0.100       0.325          0.0   0.136    0.766
hpp under-acquires, acceleration does not fix    0.100   0.158          0.108              0.175       0.000          0.0   0.891    0.885
hpp under-acquires, acceleration fixes           0.135   0.248          0.263              0.235       0.000          0.0   0.709    0.803
unresolvable                                     0.001   0.002          0.002              0.002       0.062          0.0   0.544    0.794
```
