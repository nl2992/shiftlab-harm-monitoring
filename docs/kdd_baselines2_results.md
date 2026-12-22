# Protocol 11 results: corrected baseline frontier (tracker 5 / P1.1; 2026-12-22)
Protocol: docs/kdd_baselines2_protocol.md (amendments 1 and 2, frozen before the run). Tune: seeds 96,000,000+ (15,120 rows); picks committed first (docs/kdd_baselines2_picks.json); held-out eval: seeds 96,500,000+, 12 cells x 300 reps x 14 selected points = 50,400 paths, family A, SR engine for every arm, budget 10%, strong harm. 0 budget violations; pre-onset alarms at most 0.0004. Script: scripts/analyze_kdd_baselines2.py; output docs/kdd_baselines2_raw.txt; data artifacts/kdd_raw/baselines2_{tune,eval}.csv.gz.

## Outcome
HPP (DE + horizon pacing, cfg 3: h .03, b .002, boost 1.0; best J = detection - exhaustion) holds 0.519 later-episode detection at 0.094 benign exhaustion. Differences from HPP, paired bootstrap:
| comparator (selected point) | later detection | benign exhaustion |
|---|---|---|
| pacing without pausing (corrected `HorizonPacingOnly`) | -0.128 [-0.146, -0.110] | +0.807 [+0.781, +0.832] |
| forecast-aware pacing cfg 0 | -0.014 [-0.030, +0.002] | +0.036 [+0.014, +0.057] |
| forecast-aware pacing cfg 1 | -0.083 | -0.002 |
| HPP cfg 0 / cfg 6 (same family) | -0.070 / -0.159 | -0.050 / -0.064 |
| DE-CuSum cfg 0 / cfg 4 | -0.126 / -0.204 | +0.381 / +0.141 |
| dynamic reserve (DE + reserve) cfg 8 / 10 / 11 | -0.170 / -0.193 / -0.106 | +0.141 / +0.123 / +0.468 |
| calendar reserve cfg 11 | -0.086 | +0.902 |
| paced gating | -0.124 | +0.301 |
| active-risk proxy | -0.477 | +0.906 |
References (unattainable, not tuned): full-feedback uncapped monitor 0.730 detection (ablate_confirm archive); known-onset exact oracle 0.90 power at 240 labels.

## Decision tree (roadmap P1.1)
- Pacing alone does NOT match HPP: with pausing removed the monitor exhausts 90% of benign bursts. The contribution is the combination of horizon pacing and evidence pausing, not pacing by itself. (Earlier h = 1e6 proxy was invalid: see Amendment 1.)
- Forecast pacing is the nearest competitor but is not better on either axis (detection lower by 1.4 points, exhaustion higher by 3.6); no promotion, no fresh-seed confirmation needed.
- The active-risk arm is a proxy and is labelled as such; a faithful published adaptation was not implemented.
- Result: HPP stays the primary method. Native-engine comparison (secondary) is still to do.

## Native-engine comparison (secondary; amendment 3; docs/kdd_baselines2n_raw.txt)
DE-derived arms on the fast e-process (mix), HPP / calendar reserve / paced gating on SR; picks re-selected on the native engines (docs/kdd_baselines2n_picks.json: same as SR except the dynamic reserve drops cfg 11); 46,800 held-out paths, 0 budget violations, pre-onset alarms at most 0.0011. (The "SR engine" in the header line of the raw file is the analysis script's label; this run's engine map is in scripts/run_kdd_baselines2_native.py.) Exhaustion is engine-independent (spending does not depend on the e-process), so every exhaustion difference equals the SR run; later detection falls for the mix-engine arms. Differences from HPP (cfg 3, 0.519 / 0.094): DE-CuSum -0.286 / -0.363 detection (cfgs 0 / 4); dynamic reserve -0.336 / -0.399; pacing without pausing -0.291 (exhaustion +0.807); forecast-aware pacing -0.208 / -0.271 (exhaustion +0.036 / -0.002); active-risk proxy -0.517. Conclusion unchanged and stronger: HPP is ahead of every comparator on detection and on or near the frontier on exhaustion whichever engine the baselines use; the engine choice moves the comparators' detection (up to 0.16) but not the decision. Data: artifacts/kdd_raw/baselines2n_{tune,eval}.csv.gz.
