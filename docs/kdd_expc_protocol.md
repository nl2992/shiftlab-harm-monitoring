# Exp C (R1 remainder): power under label delay, tariffs and small budgets — protocol (frozen before run)

Seeds 75,000,000 + 1000*cell + rep (new block, disjoint from all earlier blocks). 200 reps per cell, family A (the conditional null holds), strong harm, horizon 2400.
Cells: scenario in {harmful_burst, silent_deterioration} x delay in {0, 5, 25, 100} x budget in {0.05, 0.10} x tariffs in {unit, variable U[0.5,2.5]}... (tariffs variable only at delay 0 and 25 to bound cost).
Arms (frozen configs from the confirmatory run): v2@sr, de_cusum@mix, fixed_reserve@sr, paced_gate@sr, full_feedback@mix (uncapped reference).
Outputs: detection, exhaustion, false alarm; descriptive only (no gate). Reading rule: report monotone loss in power with delay; no new hypotheses.
Not done here (stays blocked/out of scope): noisy rho estimate, informative/uninformative proxies, multiple interventions (need new generators; not pursued under the diagnostic pivot).
