# Harm Monitoring 8/10 loop tracker

Branch: `research/harm-monitoring-8of10` (from `origin/paper1-reproducibility-and-wording` @ ffdbe5d). Not pushed.
Rules: freeze protocol before running; fresh seed blocks only (never 58400000 / 63200000 series); label registered vs exploratory; injected harm is never natural harm; no new algorithm search; ask before push, merge, or large downloads (EIA ~700 MB, new datasets).
Each item gets evidence (commit, doc path, or number) when checked.

## 0. Stabilise
- [x] Review PR #1 branch state (11 ahead of main, ffdbe5d)
- [x] Verify tests: 186 passed locally (34 s, .venv py3.12.2), 2026-12-15
- [x] Reconcile research records: hypotheses, experimental_protocol, related_work marked superseded (commit on branch)
- [x] Audit headline claims: docs/CLAIM_AUDIT_PHASE0.md (7.20, 7.77, 5.1 family, 15/20, 11/16, 28/32 traced; 100/100, EIA, pacing deferred to Phase 6 register)
- [x] Clean baseline commit: tests 186 pass, tree clean at this commit

## 1. General growth theory
- [x] Formalise paired-cost estimand and filtration (docs/GENERAL_GROWTH_THEORY.md)
- [x] Exact expected log-growth expression (growth_theory.py, MC-verified, 193 tests pass)
- [x] Small-signal approximation and conditions (30-40% low when bound-limited; documented, tested)
- [x] Time-varying disagreement extension (cumulative_growth, common stake; not yet applied to burst streams)
- [x] Support-bound and stake-grid effects: exact grid ratio = q/r within ~1% on all 16 second-generator cells
- [x] Diagnose second-generator failures: step 1 done (theory, grid, skew ruled out; see GENERAL_GROWTH_THEORY.md); step 2 done: in-sample best-stake selection (~25%) + pacing/prefix explain the gap; pacing share not isolated
- [x] Validate improved predictor on fresh streams: 7/8 cells at r>=0.10 within 20%, median error 3.3% (docs/heldout_stake_growth_results.md; setting I low-r unstable; constant q only)

## 2. Fair confirmatory comparison
- [x] Freeze uniform HT (no proxy) as primary comparator (docs/fair_comparison_protocol.md, frozen 2bb8c6e)
- [x] Keep uniform PPI secondary (docs/fair_comparison_protocol.md, frozen 2bb8c6e)
- [x] Fresh-seed confirmation protocol (budgets 2/5/10/20%, disagreement ~5/9/25/40%, 300 seeds/cell) (docs/fair_comparison_protocol.md, frozen 2bb8c6e)
- [x] Run four disagreement regimes (docs/fair_comparison_results.md; 7,200 streams, seeds 66000000-66000299)
- [x] 2,000-stream null calibrations: all 16 rows upper CP bound <=1.2% (docs/fair_comparison_results.md)
- [x] Paired detection and growth intervals (growth LCB>1.5; detection non-inferiority margin 5pp at high disagreement) E1 met (17.5x, LCB 14.4), E2 met (+0.49), E3 met but uninformative (both arms ~0)
- [x] Comparator fidelity audit: tests/test_fair_comparison_generator.py (spend<=budget, queries only on disagreements, bounds 5/q+eps, propensity range, matched coins/tariffs)

## 3. Temporal and delayed feedback
Results: docs/temporal_results.md (protocol 3012f7a; runner 800092e). T1 pass, T3 pass, T7 pass (109/109), T2 FAILS at phi 0.9 (1/3), T5 inconclusive (harm too weak).
- [x] Third generator (Markov-clustered disagreement, patterns stable/burst/gradual)
- [x] Vary autocorrelation and disagreement clustering (phi 0, 0.5, 0.9)
- [x] Separate harm severity from disagreement frequency (by construction; per-event excess fixed across regimes)
- [x] Early/middle/late onset (1400/2000/2600)
- [x] Fixed and random delays
- [x] Validate event-order buffer vs closed-form reference (109/109)
- [x] Event-time and wall-clock delay
- [x] Fresh null calibration (max upper bound 1.9%) and alternative confirmation

## 4. Pacing
Results: docs/pacing_confirm_results.md (protocol ec7bfa3, seeds 68000000-199). P1, P2, P3a, P3b all met as pre-stated; at budget 0.05 a 0.40 floor gives up ~83% of the horizon gain, so not recommended there.
- [x] Freeze floors 0.10/0.25/0.40 comparison
- [x] Fresh paired seeds (200/cell)
- [x] Restricted mean detection time, KM-style curves (KM is a sensitivity only; stopping is not independent censoring)
- [x] Horizon and label expenditure
- [x] Operating regimes fixed vs paced

## 5. Real-world validation (needs user approval for downloads)
- [x] Approval for prospective EIA acquisition: granted by user 2026-12-15. Pull started 2026-12-15T03:21:49Z to data/raw/eia_prospective/EBA_prospective.zip (separate from the frozen EBA.zip; gitignored). DONE 2026-12-15T03:22:01Z: 710,892,932 bytes, SHA-256 ea9ac4b4...2070 (full in data/raw/eia_prospective/EBA_prospective.zip.sha256), server Last-Modified 2026-12-14T20:39:31Z, differs from frozen EBA.zip. Gas Sensor and intrusion downloads still need separate approval.
- [x] Build prospective EIA stream (consistency check exact; 0 natural disagreements; docs/eia_prospective_results.md)
- [x] Re-run registered null: 0 alarms, VACUOUS (no disagreements)
- [x] Positive-control experiment: run, UNINFORMATIVE (injection flipped 0 CISO / 6 ERCO actions; nothing to detect)
- [x] Gas Sensor Array Drift acquired (user-approved; docs/external_datasets_provenance.md); protocol and frozen pair still to do
- [ ] Network intrusion (UNSW-NB15, CIC-IDS2017): approved but NOT downloadable by me: UNSW is a SharePoint folder, CIC requires a personal-details form. BLOCKED on user action (see provenance doc)
- [x] Frozen deployed/reference pairs (Gas Sensor only; docs/gas_sensor_protocol.md)
- [x] External-domain null and controls: Gas Sensor X1 pass, X3 pass, X2 FAIL in tasks 5,6 (docs/gas_sensor_results.md); intrusion sets not done
- [ ] Cross-domain comparison and provenance

## 6. Submission
- [x] papers/paper1_decision_drift/CLAIM_EVIDENCE_REGISTER.md (draft; Gas row pending)
- [x] Prior-art and novelty audit (screening only; docs/PRIOR_ART_AUDIT.md; authors must read 3 papers)
- [x] Reorganise to four contributions (abstract, intro list, new sec6b_confirmatory, sec7 additions, conclusion)
- [x] Abstract and conclusion (rewritten to the evidence; limits stated)
- [x] Figures: new fig_confirm (scripts/make_confirm_figure.py) from fair-comparison CSV; older figures unchanged and not regenerated
- [ ] Compile anonymous TMLR PDF: compiles, 14 pages, 0 undefined refs; LaTeX CI job added (.github/workflows/latex.yml, not yet run on GitHub)
- [x] Clean-checkout reproduction script (scripts/reproduce_from_clean_checkout.sh ran clean: 199 tests pass, figure and PDF rebuilt; raw-data studies not rerun)
- [~] Adversarial review: advisor review done and its fixes applied (exploratory/confirmatory labels, EIA provenance wording, null scope, body contradictions, anonymity checked); a FRESH human or separate-session reader is still needed
- [ ] Freeze final submission commit (waits on: push so LaTeX CI runs green; user decision on intrusion datasets; fresh reader)
