# KDD 2027 roadmap tracker (branch `kdd-2027`)

Source: user roadmap "Harm Monitoring — KDD 2027 roadmap to 8.5/10" (2026-12-19). All numeric gates are PROPOSED preregistered criteria, not results.
Freeze: tag `kdd-freeze-6ec4f22` -> commit 6ec4f22 (original paper stays reproducible). Predecessor tracker: docs/LOOP_TRACKER.md.
Rules: freeze protocol before running; fresh seed blocks; negative results preserved; injected != natural harm; if a gate fails, record it and follow the roadmap decision tree, never force the calendar. Deadlines: abstract Jan 18, full paper Jan 25 (2027).
Honesty note: items needing external data (fresh EIA, extra domains, 1M-event scale) depend on downloads/availability; mark blocked rather than fake.

## Foundations
- [x] F1 Freeze tag kdd-freeze-6ec4f22; 199 tests pass in .venv (2026-12-19). Heavy experiment re-runs not repeated; committed result docs are the reference
- [x] F2 Protocol + seed blocks frozen: docs/kdd_protocol.md
- [ ] F3 Tightly bounded uniform HT comparator (partly: fair_comparison_protocol.md)
- [ ] F4 Matched temporal baseline panel (front-loaded, uniform-temporal, reserve, GRAPA, SR/CUSUM, DE-CuSum)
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
