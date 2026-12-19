# Confirmatory test of the delay lead (protocol frozen before any run)

Lead (docs/kdd_expc_results.md, exploratory, post-hoc, family A, 200 reps, one seed block): in harmful bursts at a 10% budget, DE-CuSum-style pausing on the mix engine loses power as label delay grows (0.46/0.34/0.16/0.14 at delay 0/5/25/100) while V2 does not (0.28/0.52/0.42/0.42). Suspected mechanism: pausing is driven by revealed evidence, which is stale under delay. Confound to remove: the lead compared V2@sr with de_cusum@mix (different evidence engines), so the confirmatory test also uses de_cusum@sr.
No new method is introduced; arms are the frozen configurations of the confirmatory run (V2, de_cusum@mix, de_cusum@sr, fixed_reserve@sr, paced_gate@sr, full_feedback@mix uncapped reference).

Design. Fresh seed block 80,000,000 + 1000*cell + rep (disjoint from all earlier blocks), 300 paired replications per cell. Families A and B (B = clustered, marginal-null stress; detection only), scenarios harmful_burst, benign_burst, transient_harmful_burst (strong harm, n 2400), fixed label delay in {0, 5, 25, 100} events, budgets {5, 10, 20}%.
Detection = alarm at or after onset. Paired percentile bootstrap (2000 resamples, paired over replications, cells pooled as stated).

Gates (all in force before the run; every one is reported whichever way it goes):
- G1 (primary, the region where the lead was seen): family A, harmful_burst, budget 10%, delays {25, 100} pooled: V2@sr - de_cusum@mix >= +0.10 with 95% CI lower bound > 0.
- G2 (engine-matched): same cells, V2@sr - de_cusum@sr: lower CI bound > 0.
- G3 (generality): family A, harmful_burst, all delays {5, 25, 100} x all budgets pooled: V2@sr - de_cusum@mix lower CI bound > 0.
- G4 (mechanism): de_cusum@mix loses power with delay: family A harmful_burst, budget 10%, delay 100 minus delay 0 <= -0.15 with CI upper bound < 0.
- G5 (cost): benign_burst budget exhaustion, family A, delays {25, 100}, V2 - de_cusum@mix <= +0.10 (point estimate), and 0 hard-budget violations for all capped arms in all cells.
Transient bursts and family B are descriptive only. The lead is declared confirmed only if G1, G2 and G4 hold; G3 and G5 qualify its scope. If G1 fails, the lead is recorded as not replicated.
Limits: family A synthetic only; no new design; one horizon; V2's pooled confirmatory deficit at delay 0 (-0.091) is already recorded and unchanged.
