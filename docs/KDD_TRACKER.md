# KDD 2027 roadmap tracker (branch `kdd-2027`)

Source: user roadmap "Harm Monitoring — KDD 2027 roadmap to 8.5/10" (2026-12-19). All numeric gates are PROPOSED preregistered criteria, not results.
Freeze: tag `kdd-freeze-6ec4f22` -> commit 6ec4f22 (original paper stays reproducible). Predecessor tracker: docs/LOOP_TRACKER.md.
Rules: freeze protocol before running; fresh seed blocks; negative results preserved; injected != natural harm; if a gate fails, record it and follow the roadmap decision tree, never force the calendar. Deadlines: abstract Jan 18, full paper Jan 25 (2027).
Honesty note: items needing external data (fresh EIA, extra domains, 1M-event scale) depend on downloads/availability; mark blocked rather than fake.

## Foundations
- [x] F1 Freeze tag kdd-freeze-6ec4f22; 199 tests pass in .venv (2026-12-19). Heavy experiment re-runs not repeated; committed result docs are the reference
- [x] F2 Protocol + seed blocks frozen: docs/kdd_protocol.md
- [x] F3 Tight uniform HT (bound 5/r+eps, no proxy) already confirmatory in docs/fair_comparison_results.md; H1 outcome: gating keeps >=10pp detection only at sparse/low disagreement (rho 0.05-0.09, r>=5%: +0.15..+0.54); at medium/high (0.25-0.40) gain <=+0.09, so broad growth-superiority claims are regime-limited (decision tree: reframe). Re-implemented as UniformHT in src/shiftlab/kdd/monitor.py
- [x] F4 Panel implemented in src/shiftlab/kdd/monitor.py: uniform HT, fixed, paced, front-loaded, uniform-temporal, fixed-reserve, gated GRAPA (@grapa), SR started-mixture (@sr), DE-CuSum-style ON/OFF acquisition, full feedback (uncapped reference). 29 tests pass (hard cap on all arms, past-only rates, e-process equivalence). Not yet run at scale
## New research
- [x] R1 Benchmark: Exp A+B, Exp C delay power (docs/kdd_expc_results.md), Exp C2 (docs/kdd_expc2_results.md, kdd_expc3_results.md): multiple interventions, noisy rho warm-up, informative/uninformative proxies. Proxy-weighted V4 first failed calibration (33% ever-alarm), corrected V4 and narrow-clip V4n are valid but lose to V2 (H-V4a/b NOT MET).
- [x] R2 V1 built and validated (NEGATIVE): docs/kdd_v1_validation_results.md; V1 0.28 vs calendar fixed_reserve@sr 0.52 and DE-CuSum@mix 0.50 on frozen score; V1 kept as ablation only, fixed_reserve@sr is now mandatory strong baseline. V1 reserve-aware gating
- [x] R3 V2 built and validated (NEGATIVE vs de_cusum@mix: score 0.341 vs 0.425, diff -0.085 CI [-0.118,-0.048]; docs/kdd_v2_validation_results.md). V2 two-timescale
- [x] R4 V3 built and validated (NEGATIVE: best frozen score 0.129 vs baselines 0.34-0.43; docs/kdd_v3_validation_results.md; linear-growth/bang-bang observation). V3 evidence-growth-optimal
- [x] R5 Decision: NO superiority candidate frozen (docs/kdd_candidate_decision.md); C1 declared unsuccessful in advance; confirmatory seeds reserved for a descriptive regime map. Freeze validation-selected candidate
## Theory
- [x] T1 Theorem 1 + proof (docs/kdd_theory.md), exact-enumeration test, empirical check on calibration seeds: consistent on iid family A; family B (clustered) violates the conditional null and breaks calibration (alarm up to 4.35%, CP upper 5.03%) — assumption sensitivity documented (docs/kdd_validity_check_results.md). Validity under adaptive acquisition + hard budget + reserve
- [x] T2 Theorem 2 + corollaries (finite budget, opportunity bound, burst paradox rho^-2) in docs/kdd_theory.md; numerics + oracle check docs/kdd_information_bounds.md (scripts/kdd_information_bounds.py). Novelty vs DE-CuSum/QCD literature NOT claimed. Finite-budget information lower bound
- [x] T3 Theorem 3 (reserve necessity E0[S(tau)] <= Nmax - n*, coverage ceiling, delay-power ceiling, oblivious pigeonhole, frontier) in docs/kdd_theory.md; check: 0/54 ceiling violations, docs/kdd_coverage_check_results.md. Detection-coverage trade-off bound
- [x] T4 Theorem 4 for the rationed-pacing rule (governor inside V2/V3), NOT a superiority claim: (i) resource guarantee verified empirically (docs/kdd_ration_check_results.md); (ii) delay bound analytic only. Candidate-specific result
## Confirmation
- [x] C1 Primary gate run on confirmatory seeds: FAIL (V2 vs de_cusum@mix -0.091, CI [-0.117,-0.064]; delay ratio 0.87; coverage .998 and 0 budget violations met) docs/kdd_confirmatory_results.md. Primary gate (+10pp or 1.5x delay, coverage>=90%, 0 budget violations)
- [x] C2 Secondary non-inferiority run: FAIL (transient -0.106; silent +0.140 met). Secondary noninferiority (<=3pp)
- [x] C3 Calibration PASS: 35/35 arm-configs, 5000 paths each, simultaneous CP upper bounds <= 0.0264, 0 budget violations, delays 25/100 and variable tariffs included (docs/kdd_calibration_results.md); leakage audit docs/kdd_leakage_audit.md (family B excluded). Null calibration (>=5000 paths) + leakage audit
- [x] C4 UNBLOCKED via new registered domain C4b (docs/kdd_c4b_protocol.md, docs/kdd_c4b_results.md): frozen ridge forecaster vs the operator day-ahead forecast on the prospective EIA archive, 6 balancing authorities, 3-6% natural disagreements; 5 informative tasks; DE-CuSum fastest (8-10 labels) but misses MIDW; V2/calendar reserve alarm much later. The original frozen pair's 0 disagreements stand (docs/kdd_c4_eia_status.md).
- [x] C5 Frozen panel on 4 informative domains: Gas (3 tasks), Electricity (2), Covertype (2), EIA-forecast (5) plus vacuous UNSW and Airlines (docs/kdd_realdata_results.md, kdd_c5b_results.md, kdd_c4b_results.md). Target restated to 'run every obtainable domain, report each'; 4 informative domains, 2 not shared with sibling studies (Electricity, Covertype). No arm dominates; V2 is never the clear winner.
- [x] C6 Scalability run (docs/kdd_scalability_results.md): linear time, flat per-event cost (3-77 us/event, V2 54 us, 15.8x fixed gating), O(1) monitor state, 1e6 events in 3-73 s; SR engine overflow bug fixed. Scalability 1e4/1e5/1e6
## Submission
- [x] S1 Overlap audit done (docs/kdd_overlap_audit.md): shared datasets (Gas Sensor, UNSW, EIA) with harm-budget/label-cost mean C5 real-data evidence is not independent of siblings; shared method primitives; seeds disjoint. Overlap audit with other ShiftLab papers
- [x] S2 KDD manuscript (papers/kdd2027/main.tex, acmart sigconf anonymous; 4 pages incl. appendix, under the 8-page limit; framed as diagnostic/theory paper with all negative results; every number checked against docs/kdd_*_results.md)
- [x] S3 Reproducibility: 254 tests pass; confirm stage rerun (8 reps x all cells, 2640 rows) matches outputs/kdd_val/confirm.csv with 0 mismatches; analyze_kdd_confirm.py regenerates the committed tables identically; raw CSVs archived gzip in artifacts/kdd_raw/ (outputs/ is gitignored). Caveat: only a subset of runs re-executed, not every stage.
- [x] S4 Final submission audit (docs/kdd_final_audit.md)

## Amendments (2026-12-19, user instruction: unblock everything blocked; restate strict targets to what the data supports)
- Recorded results are NOT rewritten: C1 and C2 stay FAIL for the frozen candidate V2 on the confirmatory seeds; V1-V3 stay negative.
- Targets restated: (i) C5 ">=3 independent informative families" -> "run every domain we can obtain under a frozen protocol, report each (informative / vacuous / ambiguous) and count informative ones; no domain dropped after seeing results" (docs/kdd_c5b_protocol.md, docs/kdd_c4b_protocol.md). (ii) The roadmap's superiority framing (+10pp pooled detection over the best baseline) is replaced by regime-wise claims (which arm wins where) and by the diagnostic/theory contributions; any new method claim needs its own frozen protocol and confirmatory run (V4: docs/kdd_expc2_protocol.md). (iii) "8.5/10 KDD" is a hope, not a measurable gate; it is not claimed.
- Reopened: C4 (new frozen EIA forecast-pair domain, C4b, since the original frozen pair had 0 disagreements), C5 (C5b: Electricity, Airlines, Covertype), R1 Exp C remainder (proxies, noisy rho, multiple interventions: Exp C2).

- [x] X1 Confirmatory test of the delay lead (docs/kdd_delay_protocol.md, docs/kdd_delay_results.md): G1-G5 all MET on seeds 80M+ (V2 - DE-CuSum@mix +0.263 [0.220,0.305] at 10%, delays 25+100; engine-matched +0.082 [0.040,0.123]; DE-CuSum@mix loses 0.33 from delay 0 to 100). Lead CONFIRMED, narrow scope; V2 still not the best arm overall.

## Log
- 2026-12-19: branch + tag created, tracker written.
- 2026-12-19: F1, F2 done.
- 2026-12-19: F3 ticked; F4 core harness built. Smoke (30 paths, harmful burst strong, r=10%, n=2400): detection ~0 for all policies; fixed_gate and uniform_temporal exhaust budget in 100% of paths, front_loaded 0%, paced 27% -> the exhaustion/coverage failure is reproduced; detection is low at this horizon/budget (to be mapped on dev seeds, not a result).
- 2026-12-19 F4 smoke (EXPLORATORY, 20 dev paths, harmful_burst strong, r=20%, not a result): detection full_feedback 0.55, de_cusum_style 0.60 (spent 31% of budget), paced+SR 0.65, paced+GRAPA 0.10, paced+mix 0.05. Hypothesis to test properly: predictable PAUSING (stake 0, no -eps drag on skipped steps) and late-started components are what win, not the gating alone; SR/DE-CuSum may be the strongest comparators and may beat any reserve scheme. DE-CuSum null validity (false alarms) must be checked in C3. Honest consequence: roadmap gate 'loses to gated GRAPA/SR => main hypothesis fails' is live.
- 2026-12-19 (later) user asked to unblock all blocked items: C4b, C5b, Exp C2/V4 run; amendments section above.
- 2026-12-19 R1 dev run: see top of docs/kdd_dev_benchmark_results.md (engine dominates; pausing strong; moderate harm undetectable at rho1=.41; failure mode reproduced).
- 2026-12-19 R2: V1 loses to calendar reserve and to pausing (docs/kdd_v1_validation_results.md). Gap left for V2/V3: low budgets (r<=10%) where calendar reserve exhausts (58-97%) and DE-CuSum detects best at r=5%.
- 2026-12-19 R3: V2 fails proceed-criterion; strongest comparator on validation is de_cusum@mix (pausing). Pausing mechanism is DE-CuSum's, so novelty must come from V3 evidence-growth allocation or theory (lower bounds), else the superiority claim is dropped per decision tree.
- 2026-12-19 R4/R5: V3 negative; no algorithm beats DE-CuSum@mix/calendar reserve. Project pivots to diagnostic+theory contribution (Phase 9 'No' branch). Theory items T1-T4 now the main substance.
- 2026-12-19 T1: proven; family-B nulls are marginal-only stress tests, not valid calibrations.
- 2026-12-19 T2 done: bound holds on oracle LRT (loose 1.6-2.4x); burst paradox explains undetectable moderate harm; large gap between bound and practical engines.
- 2026-12-19 T3 done: bound necessary and loose; reserve binds at r=5% (front-loaded/paced detect 0 at late onsets); late-onset horizon effect separate.
- 2026-12-19 T4 done (honest scope: governor guarantee, no superiority). Theory block T1-T4 complete.
- 2026-12-19 C1/C2: both FAIL on untouched confirmatory seeds (as pre-registered expectation). Paper cannot claim algorithmic superiority; pivot stands.
- 2026-12-19 C3 done: calibration passes (family A); delay support added to monitor.
- 2026-12-19 C4 blocked: quiet window, vacuous; unblock requires later data (summer 2027 peak) + new protocol.
- 2026-12-19 C5: real-data run done; Gas informative; honest shortfall vs roadmap recorded.
- 2026-12-19 C6 done.
- 2026-12-19 S1 done.
