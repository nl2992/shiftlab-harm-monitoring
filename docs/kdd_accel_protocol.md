# Protocol 6 (frozen before any run): evidence-triggered acceleration for hpp

Motivation: `docs/kdd_eup_diagnosis.md`. The accelerated arm (`DELinearPaceAccel`, key `delina`) multiplies hpp's pacing rate by `mult` (clipped to 1) while ON and while the mean normalised increment over the last `win` events exceeds `thr`. All inputs are past-only, so validity is unchanged.

**Development (seeds 90,000,000+; no data from earlier blocks is reused).**
- Grid, 18 configurations: win in {100, 300} x thr in {0.003, 0.01, 0.03} x mult in {4, 100}; h 0.03, b 0.002, on_boost 1.0 as in hpp.
- Synthetic: families A (60 reps) and C (40 reps); scenarios benign_then_harm, repeated_benign_then_harm, harmful_burst, benign_burst, stable_null; onset {0.5, 0.75}; delay {25, 100}; budget 0.10. Seeds 90,000,000 + 1000*cell + rep.
- Real: the 15 informative tasks with the protocol-5 budget-scaled benign prefix, delay 25, budget 0.10 and 0.05, 12 reps, plus 6 sign-flipped null reps per task. Seeds 90,500,000 + 1000*task_index + rep.
- Arms in every run: hpp, de_cusum (h 0.05, b 0.002, on_boost 1.5), and the 18 configurations.

**Selection rule (fixed now).** A configuration is eligible when all hold: (i) zero hard-budget violations and zero pre-onset or null alarms; (ii) synthetic benign-burst exhaustion at most hpp's + 0.05, pooled over A and C; (iii) synthetic late-episode detection at least hpp's - 0.01 (repeated_benign_then_harm, pooled); (iv) real remaining budget at prefix end at least hpp's - 0.05. Among eligible configurations choose the one with the highest mean real natural-stream detection; ties (within 0.005) go to the smaller mult, then the larger thr. If none is eligible or none beats hpp's real detection by 0.01, hpp stays and the finding is recorded.

**Confirmation (after selection, seeds 91,000,000+).** The chosen configuration against hpp and de_cusum: synthetic protocol-4 panel (A 200, C 100) and the real protocol-5 panel (40 reps, 20 null). Reported as effect sizes with paired intervals; the frozen non-inferiority margin 0.03 applies to family-A first-episode detection and to the late-episode gain staying positive. The real-stream round is labeled a second round because electricity UP was diagnosed from the first.

## Amendment 1 (2026-12-20, after the development run, before any confirmation run)
1. The grid has 12 configurations (win x thr x mult = 2 x 3 x 2), not 18; the text above said 18 in error. The run used the 12.
2. The development runner executed all 23 tasks; the selection rule applies to the 15 informative tasks (full-feedback alarm at delay 0 in `artifacts/kdd_raw/realdelay.csv.gz`, the protocol-5 definition). `scripts/select_kdd_accel.py` now filters to them; `--all-tasks` reproduces the first version. Both versions are reported below.
Result of the amended selector: the same 8 of 12 configurations are eligible and the same one is picked, `acc_w300_t0.003_m4` (win 300, thr 0.003, mult 4). Informative-task real detection: hpp 0.800, de_cusum 0.692, picked 0.867 (+6.7 pp over hpp); all-task version 0.522 / 0.451 / 0.565. Remaining budget at prefix end 0.934 for hpp and the picked arm. Synthetic dev: single-episode detection 0.278 against 0.352 for hpp; late-episode 0.342 against 0.352.
