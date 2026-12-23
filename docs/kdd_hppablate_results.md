# Protocol 20 results: component ablation of HPP (ARIS Opus round 2, item 3)
24,000 runs (48 cells x 100 reps x 5 arms), seeds 99.8M+, constant 25/100, geometric 25 and tariff-dependent 25 delays (event order for the random ones), budgets 10/20%, families A and C; 0 budget violations, 0 pre-onset alarms. Raw `kdd_hppablate_raw.txt`, archive `artifacts/kdd_raw/hppablate.csv.gz`.
Levels (later-episode detection / benign exhaustion at 10% / single-episode detection):
| arm | family A | family C |
|---|---|---|
| HPP | .509 / .248 / .602 | .644 / .285 / .712 |
| no pausing | .281 / .895 / .491 | .448 / .858 / .584 |
| fixed demand (no m_t) | .325 / .590 / .614 | .410 / .718 / .736 |
| no rate floor | .509 / .248 / .602 | .644 / .285 / .712 |
| DE-CuSum | .302 / .825 / .580 | .428 / .735 / .699 |
Differences from HPP: no pausing, later detection -.228 [-.260,-.195] (A), -.196 [-.228,-.165] (C), exhaustion +.647 [+.600,+.693], +.573 [+.522,+.623]; fixed demand, later detection -.184 [-.217,-.150], -.234 [-.269,-.198], exhaustion +.343 [+.292,+.393], +.432 [+.383,+.482]; the rate floor is never active (identical paths).
H-B1 met (lower bounds +0.600 / +0.522 >= 0.30), H-B2 met (HPP - fixed_demand +.184 / +.234 >= 0.03, lower bounds > 0), H-B4 met. H-B3: floor inactive in the tested regimes.
