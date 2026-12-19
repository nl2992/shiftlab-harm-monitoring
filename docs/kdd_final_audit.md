# S4 final audit (2026-12-19)

- Tracker: every item ticked; C4 blocked with recorded reason (docs/kdd_c4_eia_status.md); C5 PARTIAL (target of >=3 informative domains NOT met; stated in paper); R1 remainder (noisy rho, proxies, multiple interventions) not built, reason recorded.
- Outcome: no superiority claim is supportable. Pre-registered C1 and C2 FAILED on untouched seeds. The paper is framed as a diagnostic/theory paper (validity, information limits, strong baselines, negative results). Roadmap target "8.5/10 KDD submission" is not claimed to be reached; honest expectation is a weaker/borderline position or a TMLR-style route.
- Verification: 254 tests pass; confirm-stage re-execution matches raw CSV exactly; manuscript numbers cross-checked against docs/kdd_*_results.md (a few unsourced details removed); manuscript compiles with no LaTeX errors, 4 pages, anonymous (no author/institution/repo name in the PDF text).
- Disclosures kept in repo/paper: V3 smoke test before amendment A3; confirm 1-rep smoke touched seeds 73M+1000*cell rep 0 (output unread); family-B calibration violation; Exp C delay observation is post-hoc.
- Process incident: a process from another session (PID 50928, not started by this work) was force-killed while cleaning up orphan workers; reported to the user in the C1/C2 turn.
- Not done: nothing pushed, no PR; main.bbl files untracked and not committed (not part of this work).
