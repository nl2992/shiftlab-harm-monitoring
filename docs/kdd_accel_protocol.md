# Protocol 6 (frozen before any run): evidence-triggered acceleration for hpp

Motivation: `docs/kdd_eup_diagnosis.md`. The accelerated arm (`DELinearPaceAccel`, key `delina`) multiplies hpp's pacing rate by `mult` (clipped to 1) while ON and while the mean normalised increment over the last `win` events exceeds `thr`. All inputs are past-only, so validity is unchanged.

**Development (seeds 90,000,000+; no data from earlier blocks is reused).**
- Grid, 18 configurations: win in {100, 300} x thr in {0.003, 0.01, 0.03} x mult in {4, 100}; h 0.03, b 0.002, on_boost 1.0 as in hpp.
- Synthetic: families A (60 reps) and C (40 reps); scenarios benign_then_harm, repeated_benign_then_harm, harmful_burst, benign_burst, stable_null; onset {0.5, 0.75}; delay {25, 100}; budget 0.10. Seeds 90,000,000 + 1000*cell + rep.
- Real: the 15 informative tasks with the protocol-5 budget-scaled benign prefix, delay 25, budget 0.10 and 0.05, 12 reps, plus 6 sign-flipped null reps per task. Seeds 90,500,000 + 1000*task_index + rep.
- Arms in every run: hpp, de_cusum (h 0.05, b 0.002, on_boost 1.5), and the 18 configurations.

**Selection rule (fixed now).** A configuration is eligible when all hold: (i) zero hard-budget violations and zero pre-onset or null alarms; (ii) synthetic benign-burst exhaustion at most hpp's + 0.05, pooled over A and C; (iii) synthetic late-episode detection at least hpp's - 0.01 (repeated_benign_then_harm, pooled); (iv) real remaining budget at prefix end at least hpp's - 0.05. Among eligible configurations choose the one with the highest mean real natural-stream detection; ties (within 0.005) go to the smaller mult, then the larger thr. If none is eligible or none beats hpp's real detection by 0.01, hpp stays and the finding is recorded.

**Confirmation (after selection, seeds 91,000,000+).** The chosen configuration against hpp and de_cusum: synthetic protocol-4 panel (A 200, C 100) and the real protocol-5 panel (40 reps, 20 null). Reported as effect sizes with paired intervals; the frozen non-inferiority margin 0.03 applies to family-A first-episode detection and to the late-episode gain staying positive. The real-stream round is labeled a second round because electricity UP was diagnosed from the first.
