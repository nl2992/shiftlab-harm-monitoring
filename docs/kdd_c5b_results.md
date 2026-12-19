# C5b results: additional real-data domains (protocol kdd_c5b_protocol.md; seeds 76,000,000+)

Hard-budget violations (spent > budget, capped arms): 0 in 7566 rows.

Facts (outcome-free): electricity:UP: 36250 events, 11491 disagreements (0.317); electricity:DOWN: 36250 events, 26274 disagreements (0.7248); airlines:DELAY: 160000 events, 1618 disagreements (0.0101); airlines:ONTIME: 160000 events, 0 disagreements (0.0); covertype:CLS1: 160000 events, 39494 disagreements (0.2468); covertype:CLS2: 160000 events, 17066 disagreements (0.1067)

## Full-feedback verdict (mix engine, eps 0.1; informative = alarms)

| task | full feedback alarm event |
|---|---|
| electricity:UP | none |
| electricity:DOWN | 4656 |
| airlines:DELAY | none |
| airlines:ONTIME | none |
| covertype:CLS1 | 66666 |
| covertype:CLS2 | none |

## Capped arms: alarm probability / median first-alarm event / mean labels at budget 0.05 / 0.10 / 0.20

| task | arm | alarm prob | median alarm event | mean labels |
|---|---|---|---|---|
| electricity:UP | v2@sr | 0.08 / 0.44 / 1.00 | 9461 / 9002 / 5425 | 1053 / 1379 / 197 |
| electricity:UP | de_cusum@mix | 1.00 / 1.00 / 1.00 | 5070 / 5070 / 5070 | 54 / 54 / 54 |
| electricity:UP | fixed_reserve@sr | 0.00 / 0.76 / 0.78 | - / 9653 / 9654 | 1697 / 1722 / 2117 |
| electricity:UP | paced_gate@sr | 0.00 / 0.04 / 0.10 | - / 9701 / 9675 | 1707 / 2384 / 3861 |
| electricity:UP | paced_gate@mix | 0.00 / 0.00 / 0.00 | - / - / - | 1707 / 2460 / 4168 |
| electricity:UP | uniform_ht@mix | 0.00 / 0.00 / 0.00 | - / - / - | 1783 / 3588 / 7192 |
| electricity:DOWN | v2@sr | 1.00 / 1.00 / 1.00 | 4753 / 4554 / 4472 | 41 / 47 / 73 |
| electricity:DOWN | de_cusum@mix | 1.00 / 1.00 / 1.00 | 4703 / 4703 / 4703 | 15 / 15 / 15 |
| electricity:DOWN | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 4559 / 4559 / 4559 | 92 / 92 / 92 |
| electricity:DOWN | paced_gate@sr | 1.00 / 1.00 / 1.00 | 5541 / 5122 / 4712 | 129 / 129 / 138 |
| electricity:DOWN | paced_gate@mix | 1.00 / 1.00 / 1.00 | 6783 / 6411 / 5309 | 251 / 255 / 261 |
| electricity:DOWN | uniform_ht@mix | 1.00 / 1.00 / 1.00 | 5018 / 4843 / 4761 | 254 / 484 / 949 |
| airlines:DELAY | v2@sr | 0.00 / 0.00 / 0.00 | - / - / - | 179 / 190 / 190 |
| airlines:DELAY | de_cusum@mix | 0.00 / 0.00 / 0.00 | - / - / - | 172 / 172 / 172 |
| airlines:DELAY | fixed_reserve@sr | 0.00 / 0.00 / 0.00 | - / - / - | 1615 / 1615 / 1615 |
| airlines:DELAY | paced_gate@sr | 0.00 / 0.00 / 0.00 | - / - / - | 452 / 756 / 1137 |
| airlines:DELAY | paced_gate@mix | 0.00 / 0.00 / 0.00 | - / - / - | 452 / 756 / 1137 |
| airlines:DELAY | uniform_ht@mix | 0.00 / 0.00 / 0.00 | - / - / - | 7952 / 15936 / 31891 |
| airlines:ONTIME | v2@sr | 0.00 / 0.00 / 0.00 | - / - / - | 0 / 0 / 0 |
| airlines:ONTIME | de_cusum@mix | 0.00 / 0.00 / 0.00 | - / - / - | 0 / 0 / 0 |
| airlines:ONTIME | fixed_reserve@sr | 0.00 / 0.00 / 0.00 | - / - / - | 0 / 0 / 0 |
| airlines:ONTIME | paced_gate@sr | 0.00 / 0.00 / 0.00 | - / - / - | 0 / 0 / 0 |
| airlines:ONTIME | paced_gate@mix | 0.00 / 0.00 / 0.00 | - / - / - | 0 / 0 / 0 |
| airlines:ONTIME | uniform_ht@mix | 0.00 / 0.00 / 0.00 | - / - / - | 7939 / 15918 / 31878 |
| covertype:CLS1 | v2@sr | 1.00 / 1.00 / 1.00 | 29452 / 27940 / 27577 | 464 / 673 / 1079 |
| covertype:CLS1 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 26630 / 26630 / 26630 | 678 / 678 / 678 |
| covertype:CLS1 | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 27273 / 27273 / 27273 | 790 / 790 / 790 |
| covertype:CLS1 | paced_gate@sr | 1.00 / 1.00 / 1.00 | 27907 / 27284 / 26959 | 474 / 855 / 1327 |
| covertype:CLS1 | paced_gate@mix | 0.00 / 0.00 / 1.00 | - / - / 92866 | 7990 / 14526 / 12391 |
| covertype:CLS1 | uniform_ht@mix | 0.86 / 1.00 / 1.00 | 94760 / 92285 / 71594 | 5020 / 8668 / 15208 |
| covertype:CLS2 | v2@sr | 1.00 / 1.00 / 1.00 | 144151 / 142291 / 142165 | 4176 / 3745 / 3775 |
| covertype:CLS2 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 71300 / 71300 / 71300 | 1427 / 1427 / 1427 |
| covertype:CLS2 | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 70774 / 70774 / 70774 | 2040 / 2040 / 2040 |
| covertype:CLS2 | paced_gate@sr | 1.00 / 1.00 / 1.00 | 98372 / 101027 / 69920 | 3067 / 3700 / 3198 |
| covertype:CLS2 | paced_gate@mix | 0.00 / 0.00 / 0.00 | - / - / - | 5874 / 8850 / 12830 |
| covertype:CLS2 | uniform_ht@mix | 0.00 / 0.00 / 0.00 | - / - / - | 7947 / 15921 / 31870 |

## Sign-flipped null (mean cost below eps): alarms per arm

| arm | alarms / streams |
|---|---|
| de_cusum@mix | 0 / 360 |
| fixed_reserve@sr | 0 / 360 |
| paced_gate@mix | 0 / 360 |
| paced_gate@sr | 0 / 360 |
| uniform_ht@mix | 0 / 360 |
| v2@sr | 0 / 360 |

## Ground truth check (post-run descriptive; scripts/analyze_c5b_truth.py)
The null is a per-time condition E[C_t | past] <= eps, so a stream whose average cost is below eps can still contain harmful windows, which the started-mixture (SR) engine is built to find. The mix-engine full-feedback verdict alone under-calls those windows (as for Gas tasks 2 and 4).
```
task | mean paired cost (stream) | mean cost late half | FF mix alarm | FF sr alarm
electricity:UP -0.0875 0.0336 None 5572
electricity:DOWN 2.1865 2.3999 4656 4516
airlines:DELAY -0.0016 -0.0031 None None
airlines:ONTIME 0.0 0.0 None None
covertype:CLS1 0.0937 0.0726 66666 26954
covertype:CLS2 0.0419 0.0687 None 69920
max rolling-window mean paired cost (window 2000 events) and the event where it peaks
electricity:UP 0.297 8711 frac windows >0.1: 0.081
electricity:DOWN 3.131 11995 frac windows >0.1: 0.927
airlines:DELAY 0.081 118791 frac windows >0.1: 0.0
airlines:ONTIME 0.0 1000 frac windows >0.1: 0.0
covertype:CLS1 0.641 92888 frac windows >0.1: 0.468
covertype:CLS2 0.619 141862 frac windows >0.1: 0.254
```
## Reading
- Informative (some window with mean paired cost above eps, and full feedback with the SR engine alarms): electricity:UP (SR full feedback at event 5572), electricity:DOWN (4516), covertype:CLS1 (26954), covertype:CLS2 (69920). Full feedback with the mix engine alarms only on electricity:DOWN and covertype:CLS1.
- Not informative: airlines:DELAY (largest 2000-event window mean 0.081 < eps; nobody alarms, uniform HT spends up to 31,891 labels for nothing), airlines:ONTIME (no disagreements: vacuous).
- On the four informative tasks the capped arms with predictable pausing or the SR engine alarm in 100% of replicates on electricity:DOWN and covertype:CLS1/CLS2 at all budgets; on electricity:UP only de_cusum@mix alarms in all replicates (5070) while V2@sr alarms in 8/44/100% of replicates at 5/10/20% and the calendar reserve and paced gating alarm at most 78%/10%. Gating with the mix engine (paced_gate@mix, uniform HT) fails on covertype:CLS2 and electricity:UP and uses far more labels than the pausing and SR arms where it does alarm (see label columns). DE-CuSum-style pausing alarms in 100% of replicates on all four informative tasks, with the earliest median alarm on electricity:UP and covertype:CLS1; on electricity:DOWN V2@sr at the 10-20% budgets (4554/4472 vs 4703) and the calendar reserve (4559) alarm slightly earlier, on covertype:CLS2 the calendar reserve (70774 vs 71300). No arm is better everywhere and V2's advantages are small and confined to one task.
- Sign-flipped null: 0 alarms in 360 streams per arm.
- Caveats: streams are time-ordered public benchmark data with strong autocorrelation (not i.i.d.), the policy pair is a modelling choice (frozen logistic vs refit, FN 5 / FP 1), alarms are monitoring behaviour not calibrated error rates; the sign-flipped null destroys autocorrelation so it is a weak calibration check.
