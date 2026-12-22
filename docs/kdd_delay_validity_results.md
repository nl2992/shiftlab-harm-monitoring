# Phase 4 results: random delays and clustered-null calibration (protocol docs/kdd_delay_validity_protocol.md; seeds 84,000,000+; 14 configs x 3 arms x 5000 paths = 210,000 paths, horizon 2400, boundary_burst = excess exactly eps; drain=True)
Raw: artifacts/kdd_raw/delay_validity.csv.gz. Budget violations: 0 in all 210,000 paths. Ever-alarm rate; simultaneous one-sided Clopper-Pearson upper bound at confidence 1 - 0.05/42 in brackets for the worst arm of each group.
| family | delay mechanism | budget | de_cusum@mix | paced_gate@sr | v2@sr |
|---|---|---|---|---|---|
| C | constant 25 | 10% / 20% | .0020 / .0042 | .0016 / .0058 | .0048 / .0100 |
| C | geometric (mean 25) | 10% / 20% | .0054 / .0066 | .0028 / .0098 | .0076 / .0146 |
| C | bursty congestion | 10% / 20% | .0064 / .0052 | .0024 / .0074 | .0060 / .0096 |
| C | tariff-dependent | 10% / 20% | .0020 / .0046 | .0024 / .0056 | .0056 / .0104 |
| C | OUTCOME-dependent | 10% / 20% | .0402 / .0354 | .0032 / .0090 | .0060 / .0254 |
| A | geometric | 20% | .0156 | .0136 | .0154 |
| A | OUTCOME-dependent | 20% | .0494 | .0160 | .0274 |
| B (violates the conditional null) | constant 25 | 10% / 20% | .0848 / .0854 | .0368 / .0800 | .0264 / .0552 |
Registered hypotheses
- H-V1 MET: family C (clustered arrivals, conditional null by design) and family A pass under constant, geometric, bursty and tariff-dependent delays; largest simultaneous upper bound 0.0205 (C geometric), all well below 0.05; 0 budget violations. Reveal-order processing with exogenous or feature-dependent delays preserves calibration, as Theorem 5's assumptions (ND + LCI) require.
- H-V2 MET: with identical arrival clustering, family B (null violated) reaches 5.5-8.5% ever-alarm (upper bounds up to 0.098) while family C stays at 0.2-1.5%. The failure of family B is therefore caused by the violated conditional null, not by temporal dependence.
- H-V3 MET: outcome-dependent delays (costly outcomes revealed early) inflate false alarms: DE-CuSum@mix 0.0494 (A) with simultaneous upper bound 0.0594 > 0.05, and 0.040/0.035 on C against 0.002-0.007 under the other delay mechanisms (7-20x); V2 0.0254-0.0274 vs 0.010-0.015 (about 2x, still below 5%). This is an assumption-violation stress test: validity is NOT claimed for informative delays.
Pass criterion (family C and A with ND delays: all simultaneous upper bounds <= 5%, 0 violations): MET.
Caveats: single scenario (boundary_burst), single mean delay (25), three arms, one horizon; the family-C construction clips the label probability where the conditional arrival probability is small, so the conditional null is met with slack in low-disagreement states; random delays not tested for the mix-engine DE-CuSum beyond ever-alarm rate.

## Correction (2026-12-22): re-run with the horizon fix (U02) and the random-delay `last_r` fix (P0.2), tracker 5 / P0.3
Same protocol, seeds (84,000,000+) and arms; 210,000 paths, 0 budget violations. Constant-delay and family-B rows are bit-identical; random-delay rows move by at most 0.003 (ever-alarm rate). Changed cells (old -> new, 10% / 20% budget): C geometric V2 .0076/.0146 -> .0094/.0132, DE .0054/.0066 -> .0052/.0096; C bursty V2 .0060/.0096 -> .0052/.0116; C tariff V2 .0056/.0104 -> .0084/.0122; C outcome DE .0402/.0354 -> .0396/.0360, V2 .0060/.0254 -> .0066/.0272; A geometric DE .0156 -> .0182, V2 .0154 -> .0178; A outcome DE .0494 -> .0518 (simultaneous upper bound 0.0620), V2 .0274 -> .0282.
H-V1 still MET: largest simultaneous upper bound over family C / A non-outcome delays is 0.0247 (A geometric, DE-CuSum); previously 0.0205. H-V2 (family B unchanged, 2.6-8.5%) and H-V3 (outcome-dependent delays inflate DE-CuSum false alarms; A: 0.0518, upper bound 0.062 > 0.05) still MET. Data: artifacts/kdd_raw/delay_validity.csv.gz (replaced; the pre-fix archive is in git history).
