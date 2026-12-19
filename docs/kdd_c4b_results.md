# C4b results: EIA forecast-pair domain (protocol kdd_c4b_protocol.md; seeds 79,000,000+)

Hard-budget violations (spent > budget, capped arms): 0 in 7566 rows.

Facts (outcome-free): US48: 25892 events, 840 disagreements (0.0324); PJM: 25727 events, 1670 disagreements (0.0649); MIDA: 25771 events, 1676 disagreements (0.065); MIDW: 25892 events, 1122 disagreements (0.0433); MISO: 25724 events, 1153 disagreements (0.0448); TEX: 25748 events, 951 disagreements (0.0369)

## Full-feedback verdict (mix engine, eps 0.1; informative = alarms)

| task | full feedback alarm event |
|---|---|
| eia:US48 | none |
| eia:PJM | 188 |
| eia:MIDA | 172 |
| eia:MIDW | 249 |
| eia:MISO | 165 |
| eia:TEX | 154 |

## Capped arms: alarm probability / median first-alarm event / mean labels at budget 0.05 / 0.10 / 0.20

| task | arm | alarm prob | median alarm event | mean labels |
|---|---|---|---|---|
| eia:US48 | v2@sr | 0.00 / 0.00 / 0.00 | - / - / - | 125 / 167 / 116 |
| eia:US48 | de_cusum@mix | 1.00 / 1.00 / 1.00 | 195 / 195 / 195 | 9 / 9 / 9 |
| eia:US48 | fixed_reserve@sr | 0.02 / 0.02 / 0.02 | 9097 / 9097 / 9097 | 596 / 596 / 596 |
| eia:US48 | paced_gate@sr | 0.32 / 0.92 / 1.00 | 9095 / 9095 / 9096 | 466 / 298 / 269 |
| eia:US48 | paced_gate@mix | 0.56 / 0.02 / 0.00 | 196 / 330 / - | 266 / 744 / 827 |
| eia:US48 | uniform_ht@mix | 0.00 / 0.00 / 0.00 | - / - / - | 1268 / 2548 / 5117 |
| eia:PJM | v2@sr | 0.72 / 0.74 / 0.96 | 17689 / 9701 / 9662 | 463 / 534 / 388 |
| eia:PJM | de_cusum@mix | 1.00 / 1.00 / 1.00 | 189 / 189 / 189 | 10 / 10 / 10 |
| eia:PJM | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 9672 / 9672 / 9672 | 371 / 371 / 371 |
| eia:PJM | paced_gate@sr | 0.92 / 1.00 / 1.00 | 17693 / 9382 / 8966 | 533 / 448 / 514 |
| eia:PJM | paced_gate@mix | 0.86 / 1.00 / 1.00 | 191 / 188 / 188 | 129 / 19 / 19 |
| eia:PJM | uniform_ht@mix | 0.00 / 0.00 / 0.08 | - / - / 273 | 1262 / 2535 / 4682 |
| eia:MIDA | v2@sr | 0.72 / 0.90 / 1.00 | 17721 / 16731 / 9704 | 461 / 483 / 392 |
| eia:MIDA | de_cusum@mix | 1.00 / 1.00 / 1.00 | 188 / 188 / 188 | 10 / 10 / 10 |
| eia:MIDA | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 9718 / 9718 / 9718 | 395 / 395 / 395 |
| eia:MIDA | paced_gate@sr | 0.96 / 1.00 / 1.00 | 17716 / 9689 / 9007 | 504 / 475 / 445 |
| eia:MIDA | paced_gate@mix | 0.92 / 1.00 / 1.00 | 190 / 172 / 172 | 81 / 19 / 19 |
| eia:MIDA | uniform_ht@mix | 0.00 / 0.00 / 0.04 | - / - / 267 | 1270 / 2541 / 4892 |
| eia:MIDW | v2@sr | 0.68 / 0.98 / 0.86 | 21655 / 9791 / 14725 | 410 / 274 / 387 |
| eia:MIDW | de_cusum@mix | 0.00 / 0.00 / 0.00 | - / - / - | 149 / 149 / 149 |
| eia:MIDW | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 13958 / 13958 / 13958 | 335 / 335 / 335 |
| eia:MIDW | paced_gate@sr | 0.98 / 1.00 / 1.00 | 9148 / 9053 / 271 | 265 / 295 / 57 |
| eia:MIDW | paced_gate@mix | 0.68 / 1.00 / 1.00 | 257 / 257 / 249 | 243 / 34 / 36 |
| eia:MIDW | uniform_ht@mix | 0.00 / 0.00 / 0.16 | - / - / 276 | 1273 / 2557 / 4313 |
| eia:MISO | v2@sr | 0.70 / 0.98 / 1.00 | 14682 / 4287 / 260 | 355 / 142 / 57 |
| eia:MISO | de_cusum@mix | 1.00 / 1.00 / 1.00 | 165 / 165 / 165 | 8 / 8 / 8 |
| eia:MISO | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 9720 / 9720 / 9720 | 259 / 259 / 259 |
| eia:MISO | paced_gate@sr | 1.00 / 1.00 / 1.00 | 8989 / 257 / 247 | 231 / 40 / 39 |
| eia:MISO | paced_gate@mix | 1.00 / 1.00 / 1.00 | 165 / 165 / 165 | 14 / 14 / 14 |
| eia:MISO | uniform_ht@mix | 0.04 / 0.04 / 0.36 | 14477 / 2754 / 271 | 1241 / 2449 / 3305 |
| eia:TEX | v2@sr | 0.74 / 0.88 / 0.98 | 20914 / 13267 / 4964 | 333 / 430 / 189 |
| eia:TEX | de_cusum@mix | 1.00 / 1.00 / 1.00 | 161 / 161 / 161 | 8 / 8 / 8 |
| eia:TEX | fixed_reserve@sr | 1.00 / 1.00 / 1.00 | 22051 / 22051 / 22051 | 520 / 520 / 520 |
| eia:TEX | paced_gate@sr | 0.04 / 1.00 / 1.00 | 183 / 172 / 172 | 650 / 49 / 23 |
| eia:TEX | paced_gate@mix | 1.00 / 1.00 / 1.00 | 154 / 154 / 154 | 12 / 12 / 12 |
| eia:TEX | uniform_ht@mix | 0.00 / 0.00 / 0.02 | - / - / 182 | 1261 / 2530 / 4981 |

## Sign-flipped null (mean cost below eps): alarms per arm

| arm | alarms / streams |
|---|---|
| de_cusum@mix | 6 / 360 |
| fixed_reserve@sr | 0 / 360 |
| paced_gate@mix | 0 / 360 |
| paced_gate@sr | 0 / 360 |
| uniform_ht@mix | 0 / 360 |
| v2@sr | 0 / 360 |

## Ground-truth check (post-run descriptive; scripts/analyze_c4b_truth.py)
```
task | mean paired cost (stream) | mean cost late half | FF mix alarm | FF sr alarm
eia:US48 0.004 -0.0249 None 9096
eia:PJM 0.0857 0.0874 188 293
eia:MIDA 0.0871 0.0876 172 292
eia:MIDW 0.094 0.0978 249 270
eia:MISO 0.1026 0.1048 165 247
eia:TEX 0.0893 0.0805 154 172
max rolling-window mean paired cost (window 2000 events) and the event where it peaks
eia:US48 0.095 8835 frac windows >0.1: 0.0
eia:PJM 0.384 17520 frac windows >0.1: 0.3
eia:MIDA 0.388 17564 frac windows >0.1: 0.299
eia:MIDW 0.216 21477 frac windows >0.1: 0.463
eia:MISO 0.241 4470 frac windows >0.1: 0.535
eia:TEX 0.225 21462 frac windows >0.1: 0.42
```
## Reading (exploratory, one prospective archive, 6 overlapping balancing-authority tasks)
- The new pair has natural disagreements (3.2-6.5% of hours), unlike the original frozen EIA pair (0 in 53 days). C4 is therefore unblocked with a new, separately registered domain; the original result stands.
- Informative tasks: PJM, MIDA, MIDW, MISO, TEX (full feedback with the mix engine alarms at events 154-249; SR full feedback 172-293). The cause is a short run of consecutive harmful disagreements ~150-200 events into the test stream (about the middle of January 2024 if no hours are missing; not checked against weather data), after which the mean paired cost over the full stream stays below eps (0.086-0.103). US48 (an aggregate of the other authorities) is not informative for the mix-engine full-feedback reference (no alarm; SR full feedback alarms at 9096; largest 2000-event window mean 0.095).
- Capped arms. DE-CuSum-style pausing alarms in 100% of replicates on US48, PJM, MIDA, MISO, TEX within 161-195 events using 8-10 labels, and never alarms on MIDW (0/50 at every budget, a miss; full feedback alarms at 249). Calendar reserve alarms on 5 of 6 tasks in 100% of replicates (US48 at 2%), at events ~9,700-22,000, i.e. much later (it spends its labels on the second half of the stream). V2@sr alarms in 68-100% of replicates on the five informative tasks (median first alarm 260-21,700, mostly thousands of events later than pausing; only MISO at 20% budget is early) and never on US48. paced_gate@mix alarms early (154-257) on the informative tasks at 10-20% budgets. Uniform HT almost never alarms (at most 36%, mostly at the 20% budget) while spending 1,200-5,100 labels. No arm dominates: DE-CuSum-style pausing is fastest where it alarms (8-10 labels), but is brittle on MIDW.
- A feature of the framework visible here: pausing arms apply factor 1 on skipped steps, so they avoid the -eps drift that full feedback accumulates on agreements; that is why DE-CuSum alarms on US48 at event 195 with 9 labels where mix-engine full feedback does not alarm at all. This is valid (Theorem 1 allows predictable pausing) and echoes the dev finding that pausing can match full feedback.
- Sign-flipped null: de_cusum@mix alarms in 6 of 360 streams (1.7%), other arms 0/360 (the flip removes autocorrelation, so this is a weak check).
- Caveats: autocorrelated real costs, e-process alarms are not calibrated error rates; overlapping tasks (US48 aggregates, PJM is inside MIDA); one 3-year window; policy pair is a modelling choice.
