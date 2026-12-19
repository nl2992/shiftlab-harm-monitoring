# Phase 2 screen results (development seeds 82,000,000+, drain=True, SR engine, family A, 100 reps/cell, 120,000 rows, 0 budget violations)
Raw: artifacts/kdd_raw/ablate_screen.csv.gz. Exploratory; no gates. Strong harmful burst detection (budget / delay):
| budget | delay | de | de_pa | v2 | v2_noburst | v2_nopause | v2_pa | fixed_reserve |
|---|---|---|---|---|---|---|---|---|
| 10% | 0 | .32 | .32 | .37 | .37 | .27 | .37 | .42 |
| 10% | 25 | .39 | .23 | .41 | .39 | .18 | .18 | .37 |
| 10% | 100 | .47 | .12 | .45 | .45 | .25 | .25 | .50 |
| 10% | 200 | .43 | .16 | .38 | .37 | .20 | .20 | .41 |
| 20% | 25 | .77 | .77 | .71 | .75 | .79 | .80 | .90 |
| 20% | 100 | .72 | .80 | .73 | .71 | .84 | .84 | .93 |
5% budget: every capped arm <= .11 at every delay. Benign-burst exhaustion (budget / delay): 10%: de 1.00/.28/.26 (25/100/200), v2 .41/.11/.08, v2_nopause .82-.86, fixed_reserve 1.00; 20%: de .02/.00/.00, de_pa 1.00 at every delay>0, v2 .00, v2_nopause .34.
Readings (screen only):
1. Once pending labels are released (drain), delay-unaware DE-CuSum on the SR engine matches V2 on detection at 10% (differences within +-0.05) and is slightly better at some cells. V2's engine-matched detection edge disappears (consistent with docs/kdd_drain_results.md).
2. V2's advantage is budget preservation on benign bursts (exhaustion .41/.11/.08 vs 1.00/.28/.26 at 10%).
3. The disagreement-burst trigger is inert: v2_noburst equals v2 within noise in detection and exhaustion. The mechanism is V2's horizon-preserving pacing plus pausing; removing pausing (v2_nopause) raises exhaustion to .8+ and lowers detection at 10%.
4. The pending-aware rule as frozen (defer OFF while any purchased label is unrevealed) is degenerate for delay >= 1/(q rho): pending is almost always > 0, so the rule equals never pausing (v2_pa == v2_nopause to the digit; de_pa exhausts on every benign burst at 20%). It is a negative result and a weak comparator; it is not the delay-adapted baseline the roadmap needs. A better delay-adapted design was NOT found in the screen.
