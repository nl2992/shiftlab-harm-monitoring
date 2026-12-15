# Claim-evidence register (draft; Gas Sensor rows to be filled when its results are committed)

Status key: **R** registered confirmatory (protocol frozen before the run), **E** exploratory/descriptive, **N** negative or null result, **V** vacuous (cannot test the claim).
"Allowed wording" is the strongest sentence the evidence supports. Costs in all real-data rows are imposed, not observed operational costs.

| # | Claim | Status | Evidence (doc / seeds) | Allowed wording | Not allowed |
|---|---|---|---|---|---|
| C1 | Paced gated HT grows evidence 7.20x (6.88-7.55) faster than correctly bounded uniform at r=0.20 | R (earlier generator) | gated_monitor_comparison_results.md; CPU replication 7.77x | "against a uniform arm that needs a wider support bound" | Present as a gating effect alone: part is bound inflation |
| C2 | Gated beats uniform HT without proxy by 5-13x | E | uniform_ht_followup_results.md | "in exploratory runs" | Headline or registered |
| C3 | Growth ratio is about q/r | E (pre-stated, exploratory) at i.i.d. disagreement; 15/16 is descriptive within a study whose endpoints E1-E3 were confirmatory | heldout_stake_growth_results.md (65000000-99): 7/8 cells at r>=0.10 within 20%, median error 3.3%; fair_comparison_results.md: 15/16 cells within 20% | "tracks q/r when disagreement is i.i.d. and the stake is fixed before the test stream" | In-sample best stake as the endpoint (biased about 25% low); any claim under clustering |
| C4 | The q/r law breaks under clustered disagreement | N (T2 failed) | temporal_results.md, autocorrelation 0.9: 1 of 3 cells within 20%, ratios 30-75% below q/r | "smaller than q/r predicts under strong clustering; no correction fitted" | Any bound or correction |
| C5 | Gating improves detection at 5-9% disagreement with budget >=5% | R | fair_comparison_results.md E2 (66000000-299): 0.487 vs 0.000, lower bound 0.440; labels within 6% | "in the sparse regime" | Generalise to medium/high disagreement (gain +0.02 to +0.09, E3 met only trivially) |
| C6 | Type I error controlled | R | fair null 66100000-1999: every cell upper bound <=1.2%; temporal null max 1.9%; EIA registered null 68/68 cells | "no excess false alarms in the tested generators" | Calibration under adaptive or autoregressive features (untested) |
| C7 | Delayed labels do not change the alarm | R | temporal T7: 109/109 alarms per delay regime (fixed buffer replay) | "event-order buffer reproduces the immediate alarm; wall-clock gap follows the prefix formula" | Claims about real label delay distributions |
| C8 | Pacing: fixed gating detects earlier than paced 0.10 at budgets 0.10, 0.20; paced processes more events at 0.05 | R | pacing_confirm_results.md (68000000-199): P1, P2, P3a, P3b confirmed | The four claims as stated | Pacing improves detection probability (it does not); floor 0.40 keeps the horizon at 0.05 (about 83% of the gain is lost) |
| C9 | EIA: monitors valid and non-alarming on real frozen windows | R for null | eia_real_data_validity_results.md: 68/68 null cells pass; only CISO-2026 (150 disagreements) is informative | "no false alarms; low disagreement limits power" | Evidence of real harm or its absence. Provenance: the local streams come from the 2026-12-13 snapshot (SHA 074c0004...), not the registered one (3a6143c4..., not on this machine). Disagreement counts match the registered results; the stream hash differs from the freeze record (f248541a vs bcb3bcbe); identity with the registered run is NOT shown |
| C10 | EIA injected-harm detection with known onset | E (descriptive) | same doc, analysis (c) | "descriptive positive control with evaluator-injected harm" | Natural harm |
| C11 | Prospective EIA validation | V | eia_prospective_results.md: 0 natural disagreements in 53 days, injection flips 0 (CISO) and 6 (ERCO) actions, nothing detected by any arm | "the prospective window was too quiet to test anything" | Any prospective validation claim |
| C12 | Alarm-time prediction | E | alarm_time_prediction_results.md: 28/32 correct, mostly non-detection | "weak predictor of delay" | Detection-time guarantee |
| C13 | Gas Sensor external domain (6 imposed-cost tasks, real drift) | R | gas_sensor_results.md; 69000000-199, null 69100000-999 | "calibrated (0/1000 false alarms, weakly informative), no spurious alarms, uses fewer labels; detection not reliably better than uniform (X2 fails in tasks 5 and 6)" | Detection superiority on real drift |
| C14 | UNSW-NB15 external domain (5 tasks, imposed costs) | R | unsw_results.md; 70000000-99, null 70100000-399 | "0/400 false alarms per cell (weakly informative); full feedback never alarms so detection is untested (X2 vacuous); label-cheap" | Any detection claim on network-intrusion data. CIC-IDS2017 not evaluated (needs user form) |
| C15 | 100 discordant wins, 0 losses at r=0.05 (McNemar p=7.9e-31) | R (earlier generator, sparse regime) | gated_monitor_comparison_results.md:16 (P2, 100 streams) | "in the registered sparse-regime block" | Generalise beyond sparse regime; fair_comparison E2 (300 streams) supersedes it as the confirmatory number |

## Stated limitations to carry into the manuscript
1. Harm is injected or imposed in every real-data analysis; no naturally occurring harm event has been detected.
2. The advantage is confined to low-disagreement regimes (about 5-12%); at 40% disagreement the ratio approaches 2.4x and detection gains vanish.
3. Fixed-stake analysis, i.i.d. disagreement; strong serial dependence breaks the q/r predictor.
4. One reference policy per domain; propensity floor 0.10 required by the support bound.
5. EIA provenance: registered snapshot not on disk; 2026-12-13 snapshot used.
