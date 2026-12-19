# KDD 2027 roadmap tracker (branch `kdd-2027`)

Source: user roadmap "Harm Monitoring — KDD 2027 roadmap to 8.5/10" (2026-12-19). All numeric gates are PROPOSED preregistered criteria, not results.
Freeze: tag `kdd-freeze-6ec4f22` -> commit 6ec4f22 (original paper stays reproducible). Predecessor tracker: docs/LOOP_TRACKER.md.
Rules: freeze protocol before running; fresh seed blocks; negative results preserved; injected != natural harm; if a gate fails, record it and follow the roadmap decision tree, never force the calendar. Deadlines: abstract Jan 18, full paper Jan 25 (2027).
Honesty note: items needing external data (fresh EIA, extra domains, 1M-event scale) depend on downloads/availability; mark blocked rather than fake.

## Foundations
- [x] F1 Freeze tag kdd-freeze-6ec4f22; 199 tests pass in .venv (2026-12-19). Heavy experiment re-runs not repeated; committed result docs are the reference
- [x] F2 Protocol + seed blocks frozen: docs/kdd_protocol.md
- [x] F3 Tight uniform HT (bound 5/r+eps, no proxy) already confirmatory in docs/fair_comparison_results.md; H1 outcome: gating keeps >=10pp detection only at sparse/low disagreement (rho 0.05-0.09, r>=5%: +0.15..+0.54); at medium/high (0.25-0.40) gain <=+0.09, so broad growth-superiority claims are regime-limited (decision tree: reframe). Re-implemented as UniformHT in src/shiftlab/kdd/monitor.py
- [~] F4 Panel: DONE in src/shiftlab/kdd (burst generator A/B, hard-capped monitor, fixed/paced/uniform HT/front-loaded/uniform-temporal/fixed-reserve; tests/test_kdd_monitor.py 16 pass). TODO: gated GRAPA, gated SR/CUSUM, DE-CuSum-style acquisition, full feedback; then dev-seed run
## New research
- [ ] R1 Disagreement/harm benchmark (Exp A,B,C; two generator families)
- [ ] R2 V1 reserve-aware gating
- [ ] R3 V2 two-timescale
- [ ] R4 V3 evidence-growth-optimal
- [ ] R5 Freeze validation-selected candidate
## Theory
- [ ] T1 Validity under adaptive acquisition + hard budget + reserve
- [ ] T2 Finite-budget information lower bound
- [ ] T3 Detection-coverage trade-off bound
- [ ] T4 Candidate-specific result
## Confirmation
- [ ] C1 Primary gate (+10pp or 1.5x delay, coverage>=90%, 0 budget violations)
- [ ] C2 Secondary noninferiority (<=3pp)
- [ ] C3 Null calibration (>=5000 paths) + leakage audit
- [ ] C4 Fresh EIA observations
- [ ] C5 >=3 application domains
- [ ] C6 Scalability 1e4/1e5/1e6
## Submission
- [ ] S1 Overlap audit with other ShiftLab papers
- [ ] S2 8-page KDD manuscript
- [ ] S3 Numerical/artifact reproducibility
- [ ] S4 Final submission audit

## Log
- 2026-12-19: branch + tag created, tracker written.
- 2026-12-19: F1, F2 done.
- 2026-12-19: F3 ticked; F4 core harness built. Smoke (30 paths, harmful burst strong, r=10%, n=2400): detection ~0 for all policies; fixed_gate and uniform_temporal exhaust budget in 100% of paths, front_loaded 0%, paced 27% -> the exhaustion/coverage failure is reproduced; detection is low at this horizon/budget (to be mapped on dev seeds, not a result).
