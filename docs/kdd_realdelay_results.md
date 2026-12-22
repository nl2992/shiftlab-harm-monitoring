# Phase 5 results: imposed-delay replay on frozen real streams (seeds 85,000,000+, drain=True; delays are IMPOSED, not historical release times)
rows 58719; budget violations 0

Informative tasks (full feedback alarms at delay 0): 15 of 23: 1, 2, 4, 5, 6, covertype:CLS1, covertype:CLS2, eia:MIDA, eia:MIDW, eia:MISO, eia:PJM, eia:TEX, eia:US48, electricity:DOWN, electricity:UP

Full-feedback verdict by delay (0/25/100): 1:111; 2:111; 3:000; 4:111; 5:111; 6:111; DoS:000; Exploits:000; Fuzzers:000; Generic:000; airlines:DELAY:000; airlines:ONTIME:000; any:000; covertype:CLS1:111; covertype:CLS2:111; eia:MIDA:111; eia:MIDW:111; eia:MISO:111; eia:PJM:111; eia:TEX:111; eia:US48:111; electricity:DOWN:111; electricity:UP:111

## Alarm probability by domain (informative tasks only; mean over tasks and budgets 10%/20%)

| domain | #tasks | arm | delay 0 | delay 25 | delay 100 | change 0->100 |
|---|---|---|---|---|---|---|
| covertype | 2 | de_cusum@mix | 1.000 | 0.500 | 0.500 | -0.500 |
| covertype | 2 | de_cusum@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| covertype | 2 | fixed_reserve@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| covertype | 2 | paced_gate@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| covertype | 2 | v2@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| eia | 6 | de_cusum@mix | 0.833 | 1.000 | 0.333 | -0.500 |
| eia | 6 | de_cusum@sr | 0.833 | 0.667 | 0.833 | +0.000 |
| eia | 6 | fixed_reserve@sr | 0.833 | 0.833 | 0.833 | +0.000 |
| eia | 6 | paced_gate@sr | 0.995 | 0.995 | 0.995 | +0.000 |
| eia | 6 | v2@sr | 0.792 | 0.830 | 0.820 | +0.028 |
| electricity | 2 | de_cusum@mix | 1.000 | 1.000 | 0.500 | -0.500 |
| electricity | 2 | de_cusum@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| electricity | 2 | fixed_reserve@sr | 0.845 | 0.845 | 0.845 | +0.000 |
| electricity | 2 | paced_gate@sr | 0.550 | 0.550 | 0.550 | +0.000 |
| electricity | 2 | v2@sr | 0.805 | 0.635 | 0.755 | -0.050 |
| gas | 5 | de_cusum@mix | 0.800 | 0.800 | 0.600 | -0.200 |
| gas | 5 | de_cusum@sr | 0.800 | 0.800 | 0.800 | +0.000 |
| gas | 5 | fixed_reserve@sr | 0.804 | 0.804 | 0.804 | +0.000 |
| gas | 5 | paced_gate@sr | 1.000 | 1.000 | 1.000 | +0.000 |
| gas | 5 | v2@sr | 0.800 | 0.800 | 0.800 | +0.000 |

H-R1: de_cusum@mix loses more (delay 0 -> 100) than v2@sr in 4 of 4 informative domains (covertype, eia, electricity, gas); than de_cusum@sr in 4 (covertype, eia, electricity, gas); both: 4. Success threshold (>=2 domains vs v2@sr): MET.

## Per task (budget 10%): alarm probability at delay 0 / 25 / 100 and median first alarm among alarmed runs

| task | arm | P(alarm) d0/d25/d100 | median alarm d0/d25/d100 |
|---|---|---|---|
| 1 | de_cusum@mix | 1.00/1.00/1.00 | 1503/4158/1673 |
| 1 | de_cusum@sr | 1.00/1.00/1.00 | 1557/1585/4360 |
| 1 | v2@sr | 1.00/1.00/1.00 | 1557/1804/2681 |
| 1 | fixed_reserve@sr | 1.00/1.00/1.00 | 1784/1809/1884 |
| 1 | paced_gate@sr | 1.00/1.00/1.00 | 1778/1804/1878 |
| 2 | de_cusum@mix | 0.00/0.00/0.00 | -/-/- |
| 2 | de_cusum@sr | 0.00/0.00/0.00 | -/-/- |
| 2 | v2@sr | 0.00/0.00/0.00 | -/-/- |
| 2 | fixed_reserve@sr | 0.02/0.02/0.02 | 3075/3100/3175 |
| 2 | paced_gate@sr | 1.00/1.00/1.00 | 3071/3096/3171 |
| 4 | de_cusum@mix | 1.00/1.00/1.00 | 7470/8265/11927 |
| 4 | de_cusum@sr | 1.00/1.00/1.00 | 7330/7446/7896 |
| 4 | v2@sr | 1.00/1.00/1.00 | 7327/7393/7430 |
| 4 | fixed_reserve@sr | 1.00/1.00/1.00 | 7327/7352/7427 |
| 4 | paced_gate@sr | 1.00/1.00/1.00 | 7359/7384/7459 |
| 5 | de_cusum@mix | 1.00/1.00/0.00 | 6350/6614/- |
| 5 | de_cusum@sr | 1.00/1.00/1.00 | 6770/3416/6594 |
| 5 | v2@sr | 1.00/1.00/1.00 | 6458/6444/6594 |
| 5 | fixed_reserve@sr | 1.00/1.00/1.00 | 6443/6468/6543 |
| 5 | paced_gate@sr | 1.00/1.00/1.00 | 3387/3412/3487 |
| 6 | de_cusum@mix | 1.00/1.00/1.00 | 5271/5419/5532 |
| 6 | de_cusum@sr | 1.00/1.00/1.00 | 5297/5320/5480 |
| 6 | v2@sr | 1.00/1.00/1.00 | 5297/5362/5471 |
| 6 | fixed_reserve@sr | 1.00/1.00/1.00 | 5323/5348/5423 |
| 6 | paced_gate@sr | 1.00/1.00/1.00 | 5283/5308/5383 |
| covertype:CLS1 | de_cusum@mix | 1.00/1.00/1.00 | 26630/28265/28013 |
| covertype:CLS1 | de_cusum@sr | 1.00/1.00/1.00 | 27287/26979/27054 |
| covertype:CLS1 | v2@sr | 1.00/1.00/1.00 | 27946/27316/27392 |
| covertype:CLS1 | fixed_reserve@sr | 1.00/1.00/1.00 | 27261/27286/27361 |
| covertype:CLS1 | paced_gate@sr | 1.00/1.00/1.00 | 27282/27307/27382 |
| covertype:CLS2 | de_cusum@mix | 1.00/0.00/0.00 | 71300/-/- |
| covertype:CLS2 | de_cusum@sr | 1.00/1.00/1.00 | 142020/69945/71043 |
| covertype:CLS2 | v2@sr | 1.00/1.00/1.00 | 142296/70275/70698 |
| covertype:CLS2 | fixed_reserve@sr | 1.00/1.00/1.00 | 70940/70966/71040 |
| covertype:CLS2 | paced_gate@sr | 1.00/1.00/1.00 | 101027/101052/101127 |
| eia:MIDA | de_cusum@mix | 1.00/1.00/0.00 | 188/214/- |
| eia:MIDA | de_cusum@sr | 1.00/1.00/1.00 | 9009/9031/9112 |
| eia:MIDA | v2@sr | 0.92/1.00/1.00 | 17270/9728/9532 |
| eia:MIDA | fixed_reserve@sr | 1.00/1.00/1.00 | 9704/9730/9804 |
| eia:MIDA | paced_gate@sr | 1.00/1.00/1.00 | 9552/9578/9652 |
| eia:MIDW | de_cusum@mix | 0.00/1.00/0.00 | -/274/- |
| eia:MIDW | de_cusum@sr | 1.00/0.00/1.00 | 21655/-/14850 |
| eia:MIDW | v2@sr | 0.98/0.92/0.92 | 5528/9788/14824 |
| eia:MIDW | fixed_reserve@sr | 1.00/1.00/1.00 | 12274/12298/12374 |
| eia:MIDW | paced_gate@sr | 1.00/1.00/1.00 | 9053/9078/9153 |
| eia:MISO | de_cusum@mix | 1.00/1.00/1.00 | 165/191/9847 |
| eia:MISO | de_cusum@sr | 1.00/1.00/1.00 | 260/283/4885 |
| eia:MISO | v2@sr | 0.94/0.98/1.00 | 5434/5493/5556 |
| eia:MISO | fixed_reserve@sr | 1.00/1.00/1.00 | 9717/9742/9817 |
| eia:MISO | paced_gate@sr | 1.00/1.00/1.00 | 257/282/357 |
| eia:PJM | de_cusum@mix | 1.00/1.00/1.00 | 189/215/17899 |
| eia:PJM | de_cusum@sr | 1.00/1.00/1.00 | 9662/9691/9065 |
| eia:PJM | v2@sr | 0.86/1.00/1.00 | 17276/9701/9778 |
| eia:PJM | fixed_reserve@sr | 1.00/1.00/1.00 | 9688/9713/9788 |
| eia:PJM | paced_gate@sr | 1.00/1.00/1.00 | 9656/9681/9756 |
| eia:TEX | de_cusum@mix | 1.00/1.00/0.00 | 161/189/- |
| eia:TEX | de_cusum@sr | 1.00/1.00/1.00 | 4963/6115/5064 |
| eia:TEX | v2@sr | 0.96/0.96/0.94 | 12619/12616/6229 |
| eia:TEX | fixed_reserve@sr | 1.00/1.00/1.00 | 22051/22076/22151 |
| eia:TEX | paced_gate@sr | 1.00/1.00/1.00 | 172/197/272 |
| eia:US48 | de_cusum@mix | 1.00/1.00/0.00 | 195/221/- |
| eia:US48 | de_cusum@sr | 0.00/0.00/0.00 | -/-/- |
| eia:US48 | v2@sr | 0.00/0.06/0.00 | -/9123/- |
| eia:US48 | fixed_reserve@sr | 0.00/0.00/0.00 | -/-/- |
| eia:US48 | paced_gate@sr | 0.94/0.94/0.94 | 9096/9121/9196 |
| electricity:DOWN | de_cusum@mix | 1.00/1.00/1.00 | 4703/4634/4866 |
| electricity:DOWN | de_cusum@sr | 1.00/1.00/1.00 | 4464/4630/4568 |
| electricity:DOWN | v2@sr | 1.00/1.00/1.00 | 4556/4822/4652 |
| electricity:DOWN | fixed_reserve@sr | 1.00/1.00/1.00 | 4557/4582/4657 |
| electricity:DOWN | paced_gate@sr | 1.00/1.00/1.00 | 5120/5145/5220 |
| electricity:UP | de_cusum@mix | 1.00/1.00/0.00 | 5070/5597/- |
| electricity:UP | de_cusum@sr | 1.00/1.00/1.00 | 5110/5496/5524 |
| electricity:UP | v2@sr | 0.22/0.06/0.12 | 8818/9536/9362 |
| electricity:UP | fixed_reserve@sr | 0.68/0.68/0.68 | 9660/9686/9760 |
| electricity:UP | paced_gate@sr | 0.02/0.02/0.02 | 9375/9400/9475 |

## Exhaustion and spend (informative tasks, delay 25, budget 10%)

| arm | exhausted share | spent/budget | pending at stop |
|---|---|---|---|
| de_cusum@mix | 0.000 | 0.138 | 9.7 |
| de_cusum@sr | 0.000 | 0.135 | 6.5 |
| fixed_reserve@sr | 0.000 | 0.173 | 4.5 |
| paced_gate@sr | 0.000 | 0.141 | 5.5 |
| v2@sr | 0.000 | 0.155 | 3.6 |

## Sign-flipped nulls (delay 25; 23 tasks x 20 reps x 3 budgets per arm)

| arm | alarms | paths | CP upper (95%) |
|---|---|---|---|
| de_cusum@mix | 3 | 1380 | 0.0063 |
| de_cusum@sr | 0 | 1380 | 0.0027 |
| fixed_reserve@sr | 0 | 1380 | 0.0027 |
| paced_gate@sr | 0 | 1380 | 0.0027 |
| v2@sr | 0 | 1380 | 0.0027 |

## Uninformative controls (full feedback never alarms at delay 0): any capped-arm alarms

0 alarms in 18000 runs over 8 tasks.

## Correction check (2026-12-22): horizon-fix re-run, tracker 5 / P0.3
Re-ran all 58,719 paths (seeds 85,000,000+, same tasks and arms). Alarm, spend, exhaustion and violation columns are identical in every row; only the `pending` column (labels unrevealed at stop) differs, in 31 rows. The analysis output is byte-identical to the one above, so no number in this document or in the manuscript changes. Archive replaced for the `pending` column.
