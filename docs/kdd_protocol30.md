# Protocol 30 (frozen before any reported run): powered real-stream detection study on EIA balancing authorities
Origin: ARIS Opus round 14 (evidence-bound weakness 1). Scope draft: `docs/kdd_protocol30_scope.md`. All arms SR engine, hard cap, drain, horizon rule; 0 budget violations required; reported as measured; no gate moved after results.

**Streams** (`scripts/build_p30_eia.py`): the 57 eligible EIA balancing authorities not used in Protocols 15 to 29 (63 eligible in total, coverage at least 90%; six used earlier: US48, PJM, MIDA, MIDW, MISO, TEX). Deployed = ridge forecaster trained before 2024; reference = the EIA day-ahead forecast; test 2024-01-01 to 2026-12-14; label = demand at or above the training 90th percentile; costs 5 (miss) and 1 (false alarm). Same construction as `build_eia_forecast.py`.

**Eligibility (outcome-free with respect to the compared arms; frozen from `docs/kdd_p30_elig_facts.csv`)**: full-feedback alarm at delay 0 on the natural stream (informative), own-window disagreement rate >= 0.01 (window = first 10% of the natural stream) and own-window mean paired excess per event <= eps = 0.1. Result of the rule: 57 candidates, 37 informative, 18 eligible (14 with rate >= 0.02, the Protocol 29 threshold, as a sensitivity subset). The lower rate threshold than Protocol 29 (0.01 against 0.02) was chosen before any arm was run, to keep the number of tasks as high as the prefix length allows; list in `docs/kdd_p30_eligible.json`.

**Design** (`scripts/run_kdd_p30.py tasks`): stream = benign own-window prefix (blocks of 50 events resampled from the first 10% of the natural stream; length Lb = ceil(0.10 * n_nat / window rate); tariff 1) then the natural stream in full. Delays 25 and 100, budgets 5% and 10%, 30 reps, seeds 99,995,000 + 1000*job + rep (job = position in the eligible list); arms hpp, de_cusum, fixed_reserve (constants as Protocol 29).

**Analysis** (`scripts/analyze_kdd_p30.py`): hpp - de_cusum, task-level bootstrap (20,000, seed 1). Primary population P: the 18 new tasks plus the 13 Protocol 29 G tasks (their archived runs are reused, not re-run), 31 tasks. Also reported: the 18 new tasks alone, the 14-task rate >= 0.02 subset, task-weighted and family-weighted (energy; the other families as Protocol 29).
- H30-1 (primary): on P, the task-weighted detection-after-change difference has 95% lower bound > 0 and point estimate >= +0.03.
- H30-2: on the 18 new tasks, task-weighted budget-left-at-the-change lower bound > 0.15.
- H30-3: 0 hard-budget violations.
- H30-4 (descriptive): benign-window (pre-change) alarm rate of HPP no higher than DE-CuSum's; per-task differences.
Expected power for H30-1 at 31 tasks is about 50% if the effect is +0.069 with between-task sd 0.195 (scope doc); a lower bound at or below zero is reported as "detection not separated from zero" with the interval.
