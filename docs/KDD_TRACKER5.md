# KDD tracker 5: finalisation roadmap (started 2026-12-22; branch kdd-2027-eup)
Supersedes the open items of KDD_TRACKER4.md / KDD_TODO.md (those items are re-listed here with new IDs; tick both when an item maps). Driven by the loop prompt in `docs/KDD_LOOP_PROMPT.md`: each tick does the first unchecked, unblocked item, then commits.

## Rules (inherited, do not relax)
- Freeze a protocol in `docs/` and commit it BEFORE any run. Fresh seed blocks only: 98,000,000+ (never reuse 86M-97.5M). Record every seed block in the item's evidence.
- Exactly 0 hard-budget violations and 0 alarms at or after the horizon. Never move a frozen gate after seeing results. No fabrication; injected harm is never natural harm.
- No open-ended algorithm search. At most ONE variant may be promoted, and only if independently confirmed on fresh seeds.
- Real-data claims: only what the task-cluster interval supports. Do not download datasets until a result appears; freeze a candidate list first, and ask the user before large or new downloads.
- Run jobs with `PYTHONPATH=src:scripts .venv/bin/python ...` via run_in_background. Never kill processes you did not start. Never commit `main.bbl`. Ask before push/merge.
- Prose: academic-writer skill, lead with the claim, state each tradeoff once with numbers. KDD 2027 limit: 8 main-content pages, references and appendix extra.
- Tick an item only with evidence (commit hash, doc path, or number). Blocked items get `[!]` plus the reason.

## Dependency order
P0 -> P1.1 -> P1.5 -> P1.4 / acceleration -> P1.2/1.3 (real data) -> P2 -> P3. Theory items (T*) run whenever the queue is waiting on a long job.

## P0 correctness
- [x] P0.1 DONE (HorizonPacingOnly in monitor.py, test_pace_only_ignores_negative_evidence, protocol 11 amendment 1; 266 tests pass) No-pausing baseline. Verified defect: `monitor.py` DELinearPace clamps S at -h and disables acquisition when S<0 (lines ~262, ~283), so `h=1e6` (Protocol 11 `pace_nopause`) allows long pauses. Fix: add `HorizonPacingOnly` (or `pause_enabled=False`) whose rate depends only on remaining budget, remaining horizon and estimated demand; unit test that a long run of negative evidence never turns acquisition off; add a dated correction amendment to `docs/kdd_baselines2_protocol.md` BEFORE re-running; fix `scripts/run_kdd_baselines2.py`; discard prior `pace_nopause` rows.
- [ ] P0.2 Random-delay evidence bookkeeping. Audit `ctx.last_r`: separate clock-tick updates from reveal-time updates; no evidence counted twice; define how simultaneous reveals enter S (one update per revealed observation, in reveal order); check recovery during no-feedback periods; tests: scalar zero delay == array of zero delays (bitwise-equal alarms), multiple reveals per tick, no reveal per tick. Check SR-engine index vs neutral-skipped factors. Write `docs/kdd_delay_bookkeeping_audit.md`; re-run affected delay results or show zero change.
- [ ] P0.3 Horizon-boundary correction finished everywhere: re-run/re-analyse U02b leftovers (noninf, held-out baselines, realprefix2, multiep), update every moved number (see KDD_TODO.md A1, U02b, D).
- [ ] P0.4 Frontier wording. Information-theoretic necessary bound N >= 2 kl(q,alpha)/kappa = 2(2.3762)/0.01851 ~ 257 (q=0.9, alpha=0.05, kappa=0.01851; verify numerically in a script). The 480 figure is the fixed equal-allocation oracle benchmark (240 labels per test, ~90% power). Separate both in `docs/kdd_information_bounds.md`, `docs/kdd_frontier_theory.md`, and `main.tex`; adaptive acquisition is not bound by the fixed-allocation benchmark.
- [ ] P0.5 Reveal-order validity. Make event-order the principal guaranteed configuration; state the full-history conditional null; zero-propensity events contribute a neutral factor; list complete assumptions; label general reveal-order performance empirical; reconcile abstract, main text and appendix proof. Prop. 4: distinguish conditional oracle power (given capacity with prob. 1-delta) from unconditional power; do not claim pow(r_0) unconditionally.
- [ ] P0.6 Budget theorem for the implemented HPP. Compute pacing pressure under the known generator laws; report distribution and maximum; check the K=1 illustration; put the probability floor in the theorem assumptions; validate the bound directly on HPP archives (not just V2). If assumptions are too restrictive, keep it as a conditional result for a class of paced policies. Complete proofs of budget-preservation and separation propositions go in the appendix. Output `docs/kdd_budget_theorem_hpp.md`.

## P1 empirical competitiveness
- [ ] P1.1 Corrected baseline frontier (Protocol 11 re-run after P0.1/P0.2): pacing without pausing (fixed), forecast-aware pacing, fixed and dynamic reserve, tuned DE-CuSum, active risk monitoring (faithful adaptation of the published method, or label clearly as a proxy), plus unattainable references (full-feedback, known-onset oracle). Common SR evidence engine first; native-engine comparison second. Apply the conditional tree: HPP clearly ahead -> keep; pacing alone matches -> shift contribution to horizon-aware acquisition and call pausing optional; forecast pacing dominates -> confirm on fresh seeds, promote at most one variant. Output `docs/kdd_baselines2_results.md`, Table 3.
- [ ] P1.2 Unknown-horizon robustness (Protocol 12 runner exists): n_hat/n in 0.5..2; report remaining budget at onset (the runner does not record it yet: add), exhaustion before onset, deadline detection, accumulated excess cost, several delay distributions. Tree: robust -> recommend without exact horizon; only near truth -> state known-horizon requirement; severe -> test ONE rolling-horizon alternative.
- [ ] P1.3 Random-delay detection power (not only calibration) and hpp boundary-null calibration (Protocol 12).
- [ ] P1.4 Protected-reserve acceleration under frozen Protocol 9 (`docs/kdd_protected_accel_protocol.md`): finish dev evaluation (reserve_synth/reserve_real archives exist in artifacts/dev), consume the declared maximum tariff rather than inferring it from validation prices; no gate relaxation. Pass -> independent confirmation on fresh seeds -> all gates -> maybe primary; fail -> acceleration is descriptive and this direction ends for KDD.
- [ ] P1.5 Regime map confirmation: freeze a rule selecting representative cells (severe benign demand then persistent harm; short strong regression with little earlier demand; long persistent regression without depletion; small budget low power); fresh replications (>= 300 per cell); paired intervals for differences. Current 40-rep labels are descriptive only (2.5 pp steps vs 3 pp thresholds).
- [ ] P1.6 Real-world evaluation (candidate list frozen first, user approval for downloads): target 30 informative tasks over 5 families (research goal, not a power guarantee); chronological non-spliced streams reported separately from injected-prefix; all-eligible-task analysis beside the informative subset; leave-one-family-out; task-weighted and family-weighted estimates. Conditional tree on the detection interval: lower bound > 0 -> improved detection; > -3 pp -> non-inferiority plus budget preservation; crosses -3 pp -> budget preservation only and restrict recommendation. Current: +38.9 pp budget, +2.4 pp detection [-13.3, +13.5], 15 tasks, 3 clusters. Note no real-prefix arm exhausted its budget, so depletion is shown on synthetic data.
- [ ] P1.7 Criteo (A3 in KDD_TODO.md; archive `artifacts/dev/criteo_w7.csv` partial): analyse H-K1/H-K3; claim only budget preservation, calibration, timing sensitivity, feasibility. 0/200 informative tasks does NOT mean harm is undetectable in principle; do not word it that way.

## P2 novelty and presentation
- [ ] P2.1 Full-paper prior-art comparison (read full texts, not snippets): horizon pacing, DE-CuSum, active risk monitoring, budgeted active testing.
- [ ] P2.2 Adaptive price-of-preservation theorem. Strict stop: nontrivial general bound -> include; only stylised two-stage -> state scope; nothing -> keep the corrected frontier. Cap at two ticks; do not delay submission.
- [ ] P2.3 Overlap check against concurrent IJCAI and TMLR manuscripts (extend `docs/kdd_overlap_audit2.md`).
- [ ] P2.4 Manuscript restructure to 8 main pages: Intro 0.9, Setting+related 1.0, HPP 0.9, Theory 1.4, Synthetic 1.5, Real 1.3, Regime+limits 0.7, Conclusion 0.3. Title unchanged. Three claims: (1) benign changes consume capacity and reduce later detection; (2) horizon-aware allocation preserves capacity and improves repeated-change detection; (3) information limits and regimes explain when preservation helps or hurts. Elevate operational metrics (800-event detection, RMST, excess cost) and Electricity UP as the rationing failure. Appendix: V1-V4 history, failed burst triggers, grids, calibration, full proofs, acceleration, per-task/per-cell tables, reproduction.
- [ ] P2.5 Regenerate every figure from corrected archives (`scripts/make_kdd_figures3.py` etc.).

## P3 submission gate
- [ ] P3.1 Full unit-test suite passes (`.venv/bin/python -m pytest -q`).
- [ ] P3.2 Every main-paper number/table reproduced from archived data (update `docs/kdd_final_audit.md`).
- [ ] P3.3 Anonymous PDF compiled, 0 undefined refs, double-blind check; main content <= 8 pages.
- [ ] P3.4 Separately anonymised reproduction artifact.
- [ ] P3.5 Open PR kdd-2027-eup -> main with ccd_pr tools; merge only after CI and user go-ahead.

## Headline numbers to keep consistent (from the roadmap review; verify against archives before citing)
HPP vs DE-CuSum: later detection +11.6 pp A / +10.4 pp C ([10.5,12.8] / [9.0,11.8]); first-episode -0.9 / -2.3 pp; 0 violations. Operational: within 800 events +6.7 / +4.4 pp; RMST -17.1 / -16.5 events; excess cost -6.1 / -8.6. Held-out frontier: HPP 54.3% det / 10.4% exh; V2 47.0 / 24.1; tuned DE-CuSum 33.3 / 22.8; paced gating 40.1 / 37.7; calendar reserve 59.0 / 100.0 (some rows predate the horizon fix). Electricity UP: HPP under-acquires vs DE-CuSum 96.3%. Acceleration (Protocol 8): later -0.8 / -1.1 pp, benign exhaustion +4.3 / +5.8 pp.

## Log
(append one line per tick: date, item, evidence)
2026-12-22 P0.1: pace_only policy + test + amendment; no prior pace_nopause results existed; baselines2 re-run belongs to P1.1
