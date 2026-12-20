# V3 evidence-growth-optimal allocation: validation protocol (frozen before running)

Model. Alternative with mean paired-cost excess e = eps + delta* per event. HT increment v = -eps + A c Q/q, B = c/q + eps, r = v/B.
E[v] = delta, E[v^2] = eps^2 - 2 eps m1 + m2/q with m1 = eps + delta*, m2 = rho (c^2+1)/2. A bet of stake lambda = min(delta B / E v^2, 0.4) has
expected log-growth g(q; rho) = lambda E r - lambda^2 E r^2 / 2 (stake-limited when the bound 5/q is large).
Allocation. Registered grid Q = {0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1}. A multiplier mu prices spend: current q_t = argmax_Q [g(q; rho_fast) - mu rho_fast p q], rho_fast = past 50-event demand;
every 25 steps mu is re-solved by bisection so that the planned future spend (remaining horizon at forecast demand rho_f) equals the remaining budget (reserve-depletion and future-availability penalties are the multiplier). q=0 (pausing) arises when growth does not justify the price; no pausing heuristic is hard-coded.
Forecast demand rho_f in {slow (400-event), average of slow and fast}. delta* in {0.1, 0.2, 0.3}. Engine in {mix, sr}. 12 configs. Hard cap and past-only inputs as in all arms.
Seeds (validation block): grid 71900000+1000*cell+rep (60 reps); head-to-head 71950000+1000*cell+rep (200 reps) vs de_cusum@mix, de_cusum@sr, fixed_reserve@sr (f=0.5, rel 0.6), paced_gate@sr, V2-best, V1-best.
Same 18 cells, strong harm, frozen selection score. Proceed-criterion: V3 beats the best tuned baseline with paired 95% bootstrap lower bound > 0. Otherwise recorded as negative; the algorithmic-superiority claim is then dropped per the roadmap tree.

## Amendment A3 (2026-12-19, before the V3 grid was run; disclosed: a 10-path smoke test on seeds 71900000-71900009 preceded it)
Finding: in the stake-limited regime (bound c/q large, stake capped at 0.4) the expected log-growth g(q) is nearly LINEAR in q (g(1)/g(0.5) ~ 2), so the pure growth-minus-price optimum is bang-bang (q in {0,1}) and, as planned, drains the whole budget early (smoke: budget exhausted in 10/10 paths for both engines, zero alarms). Linear growth gives no preference for spreading spend over time, so the future-availability requirement cannot come from the growth term alone. This is recorded as a theoretical observation (relevant to Theorem 3).
Amendment: add an explicit depletion cap q_t <= kappa * q0, q0 = remaining / ((n-t) max(rho_fast, rho_slow)) (horizon-preserving pace), kappa in {2, 4}; growth-priced pausing picks q=0 vs the cap. Grid becomes 3 delta x 2 forecast x 2 kappa x 2 engine = 24 configs. All else as above.
