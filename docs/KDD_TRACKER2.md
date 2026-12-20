# KDD tracker 2: delayed feedback x disagreement bursts x finite budgets (branch `kdd-2027`)

Source: user roadmap "KDD roadmap to 8.5/10" (second round, 2026-12-19). Predecessor: docs/KDD_TRACKER.md (all items done; checkpoint tag `kdd-checkpoint-6fdff18`).
Direction: reframe the paper from "comparing acquisition policies" to "delayed feedback + disagreement bursts + finite label budgets". No broad algorithm search. V1-V4 compressed to ablations/appendix; negatives preserved in repo.
Rules: freeze protocol before each run; fresh disjoint seed blocks (start at 81,000,000); negatives preserved; no fabrication; hard-budget violations must be exactly 0 (validity, not negotiable). Commits local, then push to origin/kdd-2027 (PR #3 is open); never merge.

## Modest success gates (restated by user instruction: "modest baselines, not crazy benchmarks")
Replaces the roadmap's +10pp / 3pp / 5pp targets. A gate is MET if:
- Engine-matched detection gain over the delay-adapted baseline: point estimate > 0 and paired 95% CI lower bound > 0 in the primary delayed region (delay >= 25). No fixed pp threshold. (Previously observed: +8.2pp.)
- Delay-free (delay 0) deterioration vs the same baseline: <= 5pp.
- Benign-burst exhaustion deterioration: <= 10pp.
- Calibration: simultaneous CP upper bound <= 5%, hard-budget violations exactly 0.
- Real data: direction predicted by the mechanism in >= 2 informative domains (not 3), no requirement that every dataset be positive.
- Theory: >= 1 correct, clearly-proved statement beyond restating existing bounds; otherwise labelled explanatory.
Failed gates are recorded and the decision tree followed (positive but small -> mechanism+theory framing; no advantage -> kill superiority claim, pivot to detectability/benchmark).

## Phase 0 Correctness
- [x] P0.1 Checkpoint tag kdd-checkpoint-6fdff18
- [x] P0.2 DONE (DISCERN + Page/Lorden/Moustakides/Lai/Tartakovsky refs added to papers/kdd2027/refs.bib, related work paragraph extended). Literature: restore DISCERN, expand quickest-change-detection review (refs.bib, related work)
- [x] P0.3 DONE (docs/kdd_theory.md 'Corrections and proof boundaries'). Correct T2-T4 statements/assumptions/proof boundaries in docs/kdd_theory.md and paper
- [x] P0.4 DONE: run_monitor now tracks requested/released/pending and has drain=; sensitivity docs/kdd_drain_results.md: the +0.082 engine-matched margin does NOT survive (V2-de_sr = -0.035 [-0.085,+0.015] with drain on dev seeds); paper caveat added; drain=True primary from now. Audit delayed-feedback bookkeeping: requested / pending / released labels; budget-exhaustion no longer drops pending labels (separate t_exhaust, t_final_reveal, t_horizon); sensitivity run with both conventions on existing cells
- [x] P0.5 DONE (Stream.max_price declared by the generator; run_monitor(max_price=) override). Max tariff a declared config parameter, not inferred from realised stream
- [x] P0.6 DONE (docs/kdd_delay2_protocol.md, committed before the screen; seed blocks 82M screen, 83M confirm). Freeze new hypotheses/metrics/seed blocks (docs/kdd_delay2_protocol.md)
## Phase 1 Theory
- [x] T5 DONE (explanatory; docs/kdd_theory.md, docs/kdd_delay_bounds.md). Delay-adjusted detectability bound kl(1-b,a) <= kappa E1[N_revealed(D)]; constant-delay opportunity bound kappa*rho*(D-d)+
- [x] T6 DONE (oblivious-schedule proposition only). Budget-delay-coverage frontier (unknown onset, delay, pending commitments, benign bursts)
- [x] T7 DONE (known-onset exact oracle; no unknown-onset oracle). Small exact-oracle model: delay-free vs delayed detectability separation
## Phase 2 Mechanism ablation (highest value)
- [x] A1 DONE (arms in scripts/run_kdd_ablate.py). Implement ablation arms on SR engine: DE-CuSum-style, V2, V2-no-burst-trigger, V2-no-evidence-gate, delay-adapted DE-CuSum, V2+pending-control
- [x] A2 DONE (docs/kdd_delay2_screen_results.md; panel frozen in protocol addendum 1). Screen representative cells (dev seeds), freeze balanced confirmatory panel
- [x] A3 DONE (docs/kdd_delay2_results.md: H-A NOT MET, H-B/C/D/E MET; Gate 2 = no detection advantage, Pareto exhaustion advantage only). Confirmatory run (fresh seeds) and analysis; outputs: paired diffs+CI, censored delays, actual spend, pending at alarm, benign exhaustion, Pareto frontier
## Phase 3 One pending-aware extension (conditional on A3)
- [x] M1 BLOCKED-BY-GATE (not pursued: pending evidence not shown to be the bottleneck; the pending-defer rule degenerates to never-pause and does not beat V2; kill criterion). Pending-aware V2 (only if pending evidence is the bottleneck); kill if it does not beat delay-adapted DE-CuSum on validation seeds
## Phase 4 Random delays + validity
- [x] D1 DONE (docs/kdd_delay_validity_results.md: ND delays valid, outcome-dependent inflate false alarms). Delay mechanisms: geometric, bursty exogenous, tariff-dependent, outcome-dependent (stress); reveal-order procedure justified
- [x] D2 DONE (family C passes, family B fails: violated null not clustering). Clustered generator satisfying the eventwise conditional null; 5,000 paths/config, simultaneous bounds
## Phase 5 Real data delay
- [x] R1 DONE (docs/kdd_realdelay_results.md: 15 of 23 tasks informative; mix-engine DE-CuSum loses detection with delay in 4 of 4 domains, engine-matched DE-CuSum and V2 do not; no recorded-release-time domain available). Delayed replay on Gas, Electricity, Covertype, EIA (all six BAs), engine-matched; Airlines/UNSW as controls; imposed vs historical delays labelled
## Manuscript
- [x] W1 DONE (papers/kdd2027/main.tex rewritten, 6 pages). Rewrite: title "Detecting Model Regressions under Delayed Feedback and Finite Label Budgets"; V1-V4/tables to appendix; figures 1-3
- [x] W2 DONE (audit appended to docs/kdd_final_audit.md). Audit numbers vs docs, update final audit, push
## Log
- 2026-12-19: all tracker-2 items ticked; Gate 2 = no detection advantage, budget-preservation Pareto only; M1 not pursued; paper rewritten (6 pages).
- 2026-12-19: post-hoc note added to docs/kdd_delay2_results.md: V2 supports a non-inferiority + exhaustion-advantage claim (not frozen, margin not pre-registered); Gate 2 record unchanged.