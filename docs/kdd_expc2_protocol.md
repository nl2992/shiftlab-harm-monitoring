# R1 Exp C (second part) and V4 (proxy-weighted two-timescale): protocol frozen before the run

Disclosure: V4 was written after the confirmatory failure of V2 and the delay observation, and smoke-tested once on 40 paths per setting (harmful_burst strong, r = 10%, sr engine, seeds 90,000-90,039, proxy corr 0 and 0.7): V4 0.175 / 0.95, V2 0.225 / 0.225. Those seeds are outside every registered block. Parameters (beta 0.5, clip [0.3, 3], V2 parameters as in the confirmatory run) are fixed here; nothing is tuned afterwards.
V4: V2 rate multiplied by clip(1 + 0.5 z, 0.3, 3), z = current proxy standardised by the running mean/sd over past disagreement events (inactive for the first 20 disagreements). Validity: q_t measurable w.r.t. past and current proxy, coin independent of the label given these, bound uses realised q_t (extension of Theorem 1; tested by cap test and calibration below).
Proxy generator (src/shiftlab/kdd/stress.py): corr * (+1 if harmful draw else -1) + sqrt(1-corr^2) N(0,1); corr in {0 (uninformative), 0.3, 0.5, 0.7}.

## Part 1: proxies (seeds 77,000,000 + 1000*cell + rep; 200 reps; family A; strong harm; n 2400; budgets 5/10/20%)
Scenarios harmful_burst, silent_deterioration, benign_burst, stable_null. Arms: v4@sr, v2@sr, de_cusum@mix, fixed_reserve@sr, paced_gate@sr, full_feedback@mix. The non-V4 arms ignore the proxy.
Hypotheses, in force before running:
- H-V4a: at corr 0.5 and 0.7, pooled harmful_burst detection V4 - V2 >= +0.10 with paired-bootstrap lower CI bound > 0.
- H-V4b: at corr 0, V4 - V2 pooled harmful_burst detection has lower CI bound > -0.05 (non-inferior), and benign-burst exhaustion V4 <= V2 + 0.05.
- H-V4c (no gate, reported): V4 vs de_cusum@mix at each corr; silent deterioration and false alarms.
Calibration: boundary_burst (excess exactly eps), r in {0.1, 0.2}, V4 at corr 0 and 0.5, 3000 paths each (seeds 77,500,000+), ever-alarm CP upper bound must be <= 0.05.

## Part 2: further stress (seeds 78,000,000 + ..., 200 reps, budgets 10/20%, arms v2@sr, v4@sr corr 0 only, de_cusum@mix, fixed_reserve@sr, paced_gate@sr, full_feedback@mix)
- Multiple interventions: scenarios benign_then_harm and harm_recover_harm (added to burst.py).
- Noisy rho: harmful_burst with policy warm-up truncated to the last 30 events, or disagreement warm-up thinned x0.5 or duplicated x2.
Descriptive only; no gates.
Honesty rule: V4's advantage under an informative proxy is expected by construction (the proxy leaks label information); the claim is limited to "a cheap informative signal helps and an uninformative one costs little", not a new state of the art without such a signal.

## Amendment A4 (2026-12-19, before any Part 1/Part 2 results were read)
The pre-registered calibration check FAILED for V4 as first written (V4v1): at excess exactly eps, ever-alarm 0.0023 / 0.0063 (proxy corr 0, r = 10% / 20%) but 0.328 / 0.211 (corr 0.5; CP upper 0.348 / 0.228), 0 budget violations; raw rows in artifacts/kdd_raw/expc2_calib_v4_invalid.csv.gz. Cause: the betting increment was normalised by B_t = c/q_t + eps with q_t depending on the current proxy, which is correlated with the label, so E[V_t/B_t | past] > 0 under the null (Theorem 1 requires B_t past-measurable). Part 1 was started and stopped before completion (output deleted, not read). Fix (V4, "v4b"): the bound uses a past-measurable lower bound of q_t, q_floor = max(0.02, lo * q_base,t) (q_base,t = V2 rate, a function of the past); V_t itself still uses the realised q_t, so it remains unbiased. Nothing else changes (beta 0.5, clip [0.3, 3]). Calibration is rerun on the same seeds (77,500,000+) with the corrected V4 before Part 1/2; all Part 1/2 hypotheses stand, and V4 results are reported only for the corrected V4. The failed V4v1 stays in the paper as a negative result: naively proxy-weighting acquisition and keeping the usual bound invalidates the monitor.

## Amendment A5 (after reading Part 1/2 results of the corrected V4; second attempt, labelled exploratory)
Result of the A4-corrected V4 (docs/kdd_expc2_results.md): H-V4a and H-V4b NOT MET; harmful-burst detection ~0.04-0.05 at every proxy correlation versus V2 0.31-0.35. The valid bound c/(lo*q_base) costs more than the proxy gains with clip [0.3, 3]. Hypothesis for one more try, fixed now: a narrower clip tightens the bound. V4n = V4 with beta 0.3, clip [0.7, 1.5]. Fresh seeds 79,500,000 + 1000*cell + rep, 200 reps, family A, strong harm, budgets 5/10/20%, scenarios harmful_burst, benign_burst, silent_deterioration, proxy corr 0 / 0.5 / 0.7, arms v4n@sr, v2@sr, de_cusum@mix; calibration of V4n at excess eps, corr 0 and 0.5, r 10%/20%, 3000 paths (seeds 79,900,000+). Same gates as H-V4a (corr 0.5, 0.7: V4n - V2 >= +0.10 with lower CI bound > 0) and H-V4b (corr 0: lower bound > -0.05). This is the last V4 variant; whatever happens is reported and there is no further tuning.
