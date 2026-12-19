# Theorem 1 empirical check (calibration seeds 72000000+10000*cell+k; 1000 paths per cell; n=600; boundary nulls)

Script `scripts/run_kdd_validity_check.py`; per-arm summary `kdd_validity_check_summary.csv`. 10 arms (paced, uniform HT, front-loaded, calendar reserve, DE-CuSum x2, V1, V2, V3, paced+GRAPA), families A and B, scenarios boundary_null and boundary_burst (excess exactly eps), budgets 5% and 20%, alarms recorded without stopping (ever-alarm over the horizon).
Measured: mean of the end-of-horizon e-value E[M_n] (should be <= 1 for a supermartingale, = 1 for a martingale at the boundary) and the ever-alarm rate against alpha = 0.05.

| family | E[M_n] range over arms | max |z| vs 1 | max ever-alarm rate | max upper CP 95% |
|---|---|---|---|---|
| A (iid arrivals: conditional null holds) | 0.987 - 1.049 | 1.24 | 0.68% | 0.98% |
| B (Markov-clustered arrivals: marginal null only) | 1.00 - 4.12 | 4.28 | 4.35% (front-loaded) | 5.03% (front-loaded) |

Reading.
- Family A agrees with Theorem 1 for all ten adaptive arms, including pausing, reserve release, evidence-triggered policies and GRAPA: no mean significantly above 1 and ever-alarm rates far below 5% (these runs only cover horizon 600 and 8,000 paths per arm, so this is consistency evidence, not a proof; the proof is in kdd_theory.md).
- Family B violates the theorem's CONDITIONAL null: arrivals are clustered, so after a disagreement the conditional cost excess is far above eps even though the marginal excess equals eps. The e-processes then are not supermartingales: E[M_n] up to 4.1 and ever-alarm rate up to 4.35% (front-loaded, upper CP bound 5.03%, i.e. slightly above alpha). Arms that bet through the whole stream (front-loaded, paced, GRAPA) suffer most; uniform HT is unaffected (1.00). This is an assumption-sensitivity finding, not a bug: Theorem 1 requires E[C_t | past] <= eps, which marginal calibration on clustered streams does not imply.
- Consequences already recorded: earlier family-B null results (no false alarms in 60-100 paths per cell) are not evidence of validity; family-B nulls must be labelled "marginal-null stress", and the confirmatory calibration (C3) will report family A as the validity check and family B as a stress test of the conditional-null assumption.
