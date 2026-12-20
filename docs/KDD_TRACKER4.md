# KDD tracker 4: from hpp to a usable monitor, and independent real evidence (started 2026-12-20; branch kdd-2027-eup)
Direction (third external review, 7.2/10): stop the open-ended algorithm search. Validate and strengthen horizon-paced pausing (hpp). Two failure mechanisms: budget depletion (greedy spends on benign bursts) and excessive rationing (hpp under-buys inside a short harm window; electricity UP). Rules as tracker 3: freeze protocols before runs, fresh seed blocks (90,000,000+: 90.0M accel dev synth, 90.5M accel dev real; 91M+ for new confirmations), exactly 0 hard-budget violations, no fabrication, no moving frozen gates. Gates are modest and data-grounded; the review's targets (+8 pp, -3 pp bounds, nominal 5%) are reported as effect sizes and as prospective targets, not pass/fail bars of earlier frozen protocols. Writing follows the anti-defensive-writing skill: lead with the claim, state each tradeoff once with numbers. Never kill processes you did not start. Run long jobs with run_in_background. Do not commit main.bbl files.

## P0 corrections
- [x] U01 DONE (docs/kdd_accel_protocol.md amendment 1; same pick acc_w300_t0.003_m4, informative real detection 0.867 vs hpp 0.800) Protocol 6 corrections: the grid has 12 configurations (2x3x2), not 18; the dev runner and selector must use only informative tasks (full-feedback alarm at delay 0 in realdelay.csv.gz, as in protocol 5). Record as a dated amendment, re-run the selector on the existing dev archives, report both versions.
- [ ] U02 Horizon-boundary audit: test that drain and pending reveals never turn a post-horizon label into a detection; unit tests near the horizon; regenerate any affected statistic or show zero change.
- [x] U03 DONE (main.tex: per-family c and tariffs, event order named as the covered configuration) Manuscript description fixes: controlled benchmark tariffs and c per family (family C variable tariffs, c=4), reveal-order validity stated as conditional on no propensity leak, chronological processing as the guaranteed configuration.
- [x] U04 DONE (docs/kdd_proof_audit.md: variance term, pathwise exhaustion event, capacity vs purchases; r_0 62 -> 60, oracle power 0.46 -> 0.50) Proof audit: Prop. 3 variance under the probability floor, Prop. 4 expected mass vs realised count, budget-to-power conversion (purchase and reveal by deadline). Fix or state the exact assumption in each case.
## Acceleration
- [ ] U05 Finish protocol 6 dev selection (informative-task filter), commit the choice, then confirm on fresh seeds 91M (synthetic protocol-4 panel and real protocol-5 panel), reported as a second round.
- [ ] U06 If simple acceleration is inadequate on a pre-stated criterion, test protected-reserve acceleration (pathwise reserve L_t), then demand-forecast pacing; stop after these two. Freeze each before running.
## Operational metrics and regime map
- [ ] U07 Deadline metrics: detection within 50/100/200/400 events, before episode end, restricted mean detection time, cumulative pre-alarm excess cost, remaining budget at onset, for hpp, de, v2 and the chosen accelerated arm.
- [ ] U08 Regime map: staged factorial over budget, benign demand/budget, harm duration, harm strength, delay/harm-duration, horizon; label regimes (greedy depletes, hpp preserves, hpp under-acquires, acceleration fixes).
## Real evidence
- [ ] U09 Timestamped delayed-feedback data: re-check Criteo attribution (conversion timestamps) availability; if retrievable, build fixed-maturity and actual-timing streams; otherwise record the blocker and use other timestamped sources.
- [ ] U10 More independent chronological tasks and application families (target 30+ tasks, 5 families where data can be obtained locally or from public downloads), leave-one-domain-out analysis, one held-out family; claim only what the interval supports.
## Baselines and robustness
- [ ] U11 Baselines: remaining-horizon pacing without pausing, forecast-aware pacing, matched-horizon active risk monitoring baseline, same information, budget, delay and engine.
- [ ] U12 Horizon misspecification (n_hat/n in 0.5..2) and random delays (geometric, bursty, heterogeneous, outcome-dependent); hpp boundary-null calibration under chronological processing.
- [ ] U13 hpp engineering cost: events per second, memory with pending labels, accelerated vs original overhead, 1M-event latency.
## Theory and paper
- [ ] U14 Two-episode price-of-preservation result: a stylised early-versus-late detection bound; prove what is tractable (label-oblivious or two-stage) and state its scope.
- [ ] U15 Manuscript-level overlap audit with sibling submissions (Harm Budget, Settled-Decision Label Acquisition, RB-DP).
- [ ] U16 Manuscript consolidation: single method, single mechanism; electricity UP expanded; V1-V4 to appendix; regenerate figures from archives; update docs/kdd_final_audit.md; merge branch via PR when the loop completes.

## U02 progress (2026-12-20)
Finding: with `drain=True` the monitor released labels revealed at or after the horizon, so 931 of 51,360 hpp-archive alarms (1.8%) and 1,849 of 121,214 multiep alarms carried an index >= n = 2,400 and counted as detections. Exact correction of the hpp archive (detected and alarm < n): hpp-de late-episode gap family A 0.1056 -> 0.0959 (repeated_benign_then_harm), family C 0.1369 -> 0.1263; first-detection gaps shrink by 1 to 1.7 pp and stay positive. Fixed in `monitor.py` (no release at or after the horizon; test `test_no_alarm_at_or_after_horizon_with_drain` fails before the fix, passes after). Re-runs on the same seeds: protocol 4 (`artifacts/dev/hpp_fixed.csv`, running), then multiep, noninf, baselines_eval, realprefix2, then re-analysis and manuscript numbers.
- [x] U02a DONE (corrected hpp-de late detection +0.116 A, +0.104 C; all gates unchanged; manuscript updated)
- [ ] U02b re-run multiep, noninf, baselines (held-out frontier), realprefix2 and re-analyse; update every manuscript number that moves
