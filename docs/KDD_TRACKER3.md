# KDD tracker 3: budget preservation as an operational advantage (started 2026-12-20)
Direction: stop the broad algorithm search. Question: does V2's lower benign-burst exhaustion buy anything downstream (detection of a later regression), at non-inferior immediate detection? Rules: freeze protocols before runs, fresh seed blocks (87,000,000+ for new work; 86,000,000 is the non-inferiority block), preserve negatives, no fabrication, never redefine a failed hypothesis, hard-budget violations exactly 0.
Gates are deliberately modest and data-grounded (user instruction, repeated): we require a CI bound on the right side of zero or of a stated modest margin, not large effect sizes. Effect sizes are reported either way. Anything the data reject is recorded as such. The pasted roadmap's larger numbers (10pp, 5pp, 0.02) are treated as targets to report against, not pass/fail bars. Margin for detection non-inferiority is 0.03 (frozen in docs/kdd_noninf_protocol.md before the run).
Existing numbers (Phase 2 confirmatory, docs/kdd_delay2_results.md): detection de .469 / v2 .465; benign exhaustion .253 / .104; censored median lag 712 / 860.

Writing rule (user, 2026-12-20; the aim is to limit defensiveness and harshness about issues): all manuscript text and docs follow the anti-defensive-writing skill (~/.claude/skills/anti-defensive-writing): lead with the claim, state scope positively, put necessary limitations once in the methods/limitations sections. The skill keeps unfavorable results that affect the conclusion: issues are stated once, as scoped tradeoffs with their numbers, without negative framing; results are never hidden and frozen gates are never moved after seeing data.

## Phase 0 correctness
- [x] T01 DONE (docs/kdd_reveal_order.md; prefix-order fallback in run_monitor(order="prefix"); counterexample shows reveal-order inflation, event order does not; reveal-order validity for engines remains empirical) reveal-order validity: define acquisition/observation/reveal filtrations, counterexamples (disagreement- and tariff-dependent delays), chronological-prefix fallback; proof or stated boundary. Gate: rigorous statement plus counterexample tests; where a proof fails, say so.
- [x] T02 DONE (docs/kdd_audit_t02.md: 9/9 arms reproduced from raw, 0 violations in 5 archives) bookkeeping audit: drain, post-horizon labels, identical information across arms, three times separated, regenerate principal results from raw archives. Gate: zero discrepancies.
- [x] T03 DONE (docs/kdd_protocol3.md, scripts/run_kdd_multiep.py, new scenarios in burst.py; confirmatory seeds 88,000,000) freeze protocol 3 (hypotheses, seed blocks, margins, tuning budgets, inclusion/exclusion rules) before any T07+ confirmatory run.
## Phase 1 confirm positive result
- [x] T04 DONE (docs/kdd_noninf_results.md: V2-de +0.0008 [-0.0041,+0.0058] panel A, +0.0142 [+0.0082,+0.0203] panel C; margin 0.03 met) detection non-inferiority: run frozen (docs/kdd_noninf_protocol.md, seeds 86,000,000, margin 0.03, panels A and C). Gate: LCB of V2-de > -0.03.
- [x] T05 DONE (benign exhaustion -27.7 pp panel A, -33.7 pp panel C, 0 violations; remaining-budget trajectory in protocol 3 as rem_at_onset) exhaustion: same run; gate: V2 no worse than de (upper bound < +0.03); report reduction, remaining budget through the horizon (add time series).
- [x] T06 DONE (docs/kdd_latency_results.md: V2 trades +67 events mean detection time [+61,+74] for 15 pp lower benign exhaustion) latency: restricted mean detection time, deadline-specific detection, cumulative undetected loss, detection at matched false-alarm control. No strict-Pareto claim if lag worsens (observed +20.8% median).
- [x] Decision Gate 1: non-inferiority and preservation both met on two families; proceed to Phase 2 (multi-episode run in progress, seeds 88,000,000).
## Phase 2 downstream detection
- [x] T07 DONE (scenarios repeated_benign_then_harm and benign_then_silent added; panel frozen in docs/kdd_protocol3.md before the run) multi-episode benchmark (benign->harmful, harmful->recovery->harmful, repeated benign->persistent, silent deterioration after benign); reuse existing scenarios as development data, freeze a separate confirmatory panel.
- [x] T08 DONE (late detection, remaining budget at onset, exposure, deadline recall, survival, pre-onset false alarms; single-alarm runs so no reset control needed) metrics: late-episode detection, remaining budget at harmful onset, cumulative undetected loss, deadline recall, monitoring survival; control false alarms across resets.
- [x] T09 DONE (engine/budget/opportunity matched; pausing ablation; calendar reserve reference; trigger removal in T13 had no effect: docs/kdd_baselines_results.md). Mechanism isolation.
- [x] T10 DONE (docs/kdd_multiep_results.md: late-episode detection +5.3 pp [+4.7,+5.9] family A, +6.2 pp [+5.4,+7.0] family C; remaining budget at onset +0.10/+0.13; first-episode -1.5 pp within bound; 0 violations in 470,400 paths) independent confirmation. Gate: late-episode detection difference V2 - de with 95% CI lower bound > 0, no material loss in first-episode detection (within 0.03), replicated in >=2 generator families (A and C). Effect size reported against the 5pp target.
## Phase 3 baselines
- [x] T11 DONE (docs/kdd_baselines_results.md; 14 configurations, 0 violations; V2 not 0.03-dominated; improves on 4 of 7 families). Matched baselines.
- [x] T12 DONE (held-out frontier in docs/kdd_baselines_results.md). Efficiency frontiers.
- [x] T13 DONE (burst trigger dropped, equivalent within 0.03; simplest defensible algorithm = DE-CuSum pausing + horizon pacing, de_linpace cfg 3 on the dev best-J rule; fresh-seed confirmation in docs/kdd_protocol4.md). Simplest algorithm.
## Phase 4 external validity
- [x] T14 DONE as frozen (docs/kdd_realprefix_results.md): H-P3 and H-P4 met; the 600-event prefix is small against real horizons, so V2's pacing costs natural-stream detection (-0.087). Scale-matched replay with the simplified algorithm is protocol 5 under T17.
- [x] T15 BLOCKED, reason recorded 2026-12-20: the one verified candidate with genuine click-to-conversion delays (Criteo Sponsored Search Conversion Log) is no longer hosted (its page redirects to the lab homepage, the former direct link returns 404, no mirror found); the local domains (EIA, gas, covertype, electricity) carry no per-label availability time. T16 proceeds with imposed delays on the four real domains and states that the delays are imposed. A genuinely delayed dataset remains the open external-validity item for the paper's limitations section. naturally delayed dataset (candidates: credit repayment, timestamped forecasts, trips, fraud). Verify availability and timestamp provenance; if none can be obtained, mark BLOCKED with the reason. No synthetic stand-in presented as real.
- [x] T16 DONE as frozen (docs/kdd_realprefix_results.md): injected and natural parts separated; H-P1/H-P2 measured, scale-matched follow-up in protocol 5.
- [x] T17 DONE (docs/kdd_realprefix2_results.md): budget +39 pp at the prefix end on real streams, detection +0.024 overall (higher in EIA and gas, lower in one OpenML task), 0 violations, 0 false alarms; overlap audit recorded.
## Phase 5 theory
- [x] T18 DONE (docs/kdd_theory.md T8: high-probability remaining-budget bound under horizon pacing, conditional on bounded pacing pressure; independent of delay; empirical check in T20) resource-preservation guarantee (high-probability remaining budget at a future onset) if provable; else keep T5-T7 as explanatory.
- [x] T19 DONE (docs/kdd_theory.md T9: greedy second-episode power <= alpha after a burst with mass >= N_max; paced holds >= 62 labels (oracle power 0.46) at t0 in the stated instance; immediate-episode price 0.90 -> 0.68 oracle power stated) separation result (immediate-power-optimal policy depletes budget; preserving policy wins later) if provable.
- [x] T20 DONE (docs/kdd_theory_emp.md: V2 above the Proposition 8 bound in all family-A cells; advantage tracks scarcity, correlation +0.74) theory-to-empirics (delay, disagreement frequency, scarcity, number of benign episodes, horizon).
## Phase 6 manuscript
- [x] T21 DONE (papers/kdd2027/main.tex rewritten around budget preservation; title 'Preserving Audit Capacity for Sequential Model Regression Detection under Delayed Feedback'; 7 pages, clean compile; anti-defensive style). Review in T23.
- [x] T22 DONE (Fig. 1 depletion, frontier, HPP by delay, real-stream panel; validity under delay in Table 1 and ceiling figure kept in appendix; scripts/make_kdd_figures3.py regenerates from artifacts/kdd_raw).
- [x] T23 DONE (docs/kdd_reviewer_audit.md: three-perspective audit; edits applied to main.tex: validity wording, budget-pacing related work with verified citation, family-C first-episode interval, free-parameter sentence).
- [x] T24 DONE (docs/kdd_final_audit.md: 259 tests pass; all analyses reproduce from artifacts/kdd_raw; 0 violations; anonymity and format checked).

## Decision tree (from roadmap)
T04+T05 pass -> T07-T10 downstream; benefit -> method paper, none -> resource-efficiency study. T04/T05 fail -> pre-specified subgroup frontier or stop algorithm search (diagnostic/theory paper). Baselines and real replication both pass -> finalise; one passes -> narrow claims; both fail -> reassess venue.

## Log
- 2026-12-20: tracker created; T04/T05 run (seeds 86,000,000) restarted after workers were lost (first launch hung with no output); runner now writes per cell.
- 2026-12-20: T01 done: proof boundary stated (needs LCI + propensity non-leak), counterexample test, prefix fallback + test (59 monitor tests pass).
- 2026-12-20: T02 done: principal Phase 2 table regenerated from raw with 0 mismatches; 0 budget violations in all archives.
- 2026-12-20: T03 done: protocol 3 frozen before any multi-episode run (H-M1..M5, seeds 88,000,000); new scenarios repeated_benign_then_harm and benign_then_silent.
- 2026-12-20: T06 done: V2 reaches equal end-of-horizon detection with +67 events mean detection time; framed as a resource/timeliness trade-off, tested downstream in T07-T10.
- 2026-12-20: installed anti-defensive-writing skill; writing rule added above (applies to T21-T22 and all docs).
- 2026-12-20: T04/T05 done: all five hypotheses of docs/kdd_noninf_protocol.md met on families A and C (368,000 paths, 0 violations). Decision Gate 1 passed. Multi-episode confirmatory run started (seeds 88,000,000).
- 2026-12-20: T15 candidate identified (Criteo Sponsored Search); download needs the user's approval for the licence terms and file size.
- 2026-12-20: T18 done: Proposition 8 (Freedman-based, delay-independent) in docs/kdd_theory.md.
- 2026-12-20: T15 marked blocked (candidate dataset no longer hosted). Loop prompt updated: merge authorized by user; PR #3 merged (4e517b0).
- 2026-12-20: T14/T16 protocol frozen (benign prefix injected before each real stream; budgets 5/10 fixed from the synthetic grid).
- 2026-12-20: T11-T13 protocol frozen (equal tuning budget, held-out frontier, trigger-free decision rule).
- 2026-12-20: Figure 1 (resource depletion) built: scripts/make_kdd_fig_depletion.py -> papers/kdd2027/fig_depletion.pdf (200 reps, seeds 89,300,000): remaining budget at harmful onset 0.56 (V2) vs 0.24 (DE-CuSum) in benign_then_harm, strong harm, delay 25, budget 10%.
- 2026-12-20: T19 done: Proposition 9 (separation in the oracle model) with a numeric instance.
- 2026-12-20: T07, T08, T10, T20 done; T09 mostly done. Multi-episode confirmation: late-episode detection +5.3 pp (A) and +6.2 pp (C), all frozen gates met. Next: real-data prefix replay (T14/T16), baselines (T11-T13).

- 2026-12-20: T09, T11-T13 done: horizon pacing is the active ingredient; trigger dropped; simplest algorithm = DE-CuSum pausing + horizon pacing. Protocol 4 (confirmation of the simplified algorithm) next.
- 2026-12-20: Protocol 4 frozen (docs/kdd_protocol4.md, scripts/run_kdd_hpp.py, seeds 89,400,000): fresh-seed confirmation of horizon-paced pausing; run started.
- 2026-12-20: Protocol 4 done (docs/kdd_hpp_results.md): all family-A hypotheses met; hpp late detection +0.127 over DE-CuSum, benign exhaustion -0.411, 0 violations. Awaiting real-data prefix replay (T14/T16).

- 2026-12-20: T14/T16 done (docs/kdd_realprefix_results.md): remaining budget +4.4 pp, 0 false alarms, natural detection -8.7 pp at this prefix scale. Protocol 5 (budget-scaled prefix, horizon-paced pausing) next.


- 2026-12-20: T17 done; Phase 4 (T14-T17) complete. PR into main next, then T21-T24.

- 2026-12-20: T21 manuscript rewrite done (7 pages). T22 figures, T23 reviewer audit, T24 final audit remain.

- 2026-12-20: T22 figures done. T23 reviewer audit and T24 final audit remain.

- 2026-12-20: T23 reviewer audit done. T24 final audit remains.

- 2026-12-20: T24 done. All items checked or blocked (T15). PR into main, then stop the loop.
