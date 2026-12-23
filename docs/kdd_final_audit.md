# T24: reproducibility and submission audit (2026-12-20)
- Tests: 259 passed (budget caps, past-only rates, pending-label bookkeeping, reveal/prefix order, baseline classes).
- Tables from raw archives: the analysis scripts rerun on artifacts/kdd_raw/*.csv.gz reproduce the committed raw outputs exactly (bootstrap seeded): protocol 4 (hpp.csv.gz), protocol 5 (realprefix2.csv.gz), baselines held-out (baselines_eval.csv.gz), multi-episode (multiep.csv.gz), non-inferiority (noninf.csv.gz; one trailing newline differs). Figures regenerate from the archives with scripts/make_kdd_figures3.py.
- Numbers in the manuscript trace to docs/kdd_hpp_results.md, kdd_multiep_results.md, kdd_noninf_results.md, kdd_baselines_results.md, kdd_realprefix_results.md, kdd_realprefix2_results.md, kdd_theory.md and kdd_reveal_order.md.
- Budget violations: exactly 0 in every archive (about 1.2 million paths across the non-inferiority, multi-episode, baseline, protocol 4 and real-data runs).
- Protocols frozen before each run (git history: protocol commit precedes run commit for protocols 3, 4, 5, baselines and real-prefix).
- Anonymity: main.tex contains no author, institution or repository names or URLs; the supplement paths are relative (docs/, scripts/, artifacts/).
- Format: acmart sigconf, anonymous review mode, clean compile, 8 pages including references.
- Data availability: all public datasets (Gas Sensor, UNSW-NB15, OpenML Electricity/Forest cover/Airlines, EIA); T15 (a dataset with recorded label-availability times) is blocked because no verified hosted candidate was reachable, and the paper states that delays and the prefix are imposed.

## Update 2026-12-23 (P3.1, P3.2)
- Tests: 279 passed (`pytest -q`).
- `scripts/audit_kdd_paper_numbers.py` recomputes the headline manuscript numbers from `artifacts/kdd_raw` and checks that each appears in `papers/kdd2027/main.tex` (output `docs/kdd_final_audit_numbers.txt`): Protocol 4 differences on families A and C (late detection, exhaustion, single-episode, budget at onset), 180,000 arm-paths, Protocol 15 panel sizes and budget/detection means, out-of-family and Criteo sizes and budget numbers, and zero hard-budget violations across every archive with a `viol` column. 0 failures.
- Interval endpoints, ablation and appendix tables are reproduced by the per-protocol analysis scripts whose raw outputs are committed under `docs/*_raw.txt`.
- Archives added this stretch: `p15_{prefix,chron}`, `ofam`, `baselines3_eval`, `criteo_w7`, robust, reserve and regime confirmations.
