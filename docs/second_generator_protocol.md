# Do the gain and alarm-time predictions hold on a second stream generator? Exploratory protocol

Written before any monitor run on this generator. It was chosen after all earlier results and
replaces none of them.

**Generator** (`scripts/run_second_generator.py`), independent of the registered one:

- Features `x1, x2`: independent unit-variance Student-t(5), independent across events (the first
  generator uses Gaussians).
- Outcome: `P(Y=1|x) = logistic(g/0.25)`, curved score `g = x1 + 0.6 sin(2 x2) - 0.5` (the first
  is linear with a probit link).
- Reference policy: act when `P >= 1/6`, cost-optimal for this law with FN 5, FP 1.
  Deployed policy: act when `P >= tau`.
- Harm: from event 1600, `g` gains `delta * exp(-5|g|)` in the outcome law; policies are unchanged.
- Tariffs, monitors, budgets, tolerance 0.1, level 0.05 and the 3200-event layout are unchanged.

**Settings.** G (`tau` 0.35, `delta` 1.5), H (0.40, 0.75), I (0.30, 1.5), N (0.35, 0, null check).

**Choice of settings.** A pre-check with no monitors (20 streams, seeds 64000000-64000019) required
the expected excess cost to be at most 0.1 over events 800-1599 and above 0.1 from event 1600 in
every stream. G, H and I pass. Thresholds 0.5 and above exceed the tolerance before any harm, and
0.2-0.3 with small `delta` give too little harm.

**Added before any monitor run.** The pilot predictions for G, H and I contained no `T <= 800`, so
they could not test a delay claim. J (`tau` 0.40, `delta` 1.5; passes the same pre-check) was added
for that reason. Predictions for G, H and I did not change.

**Arms.** `gated_ht_paced`, and uniform HT without a proxy, run as the same replay with every event
treated as a disagreement (fixed rate `r`, bound `5/r + 0.1`). On old streams these calls reproduce
the earlier detections and label counts in 64 of 64 checks.

**Seeds.** Pilot 64100000-64100099 (paths only, no monitor). Test 64200000-64200099. Budgets
0.02/0.05/0.10/0.20.

**Claim 1, gain.** Post-onset growth ratio `q/r`, `q = min(1, max(0.10, r/rho))`, `rho` the post-onset
disagreement rate, tolerance 15%, with both estimators (stake per stream; one stake per cell).

**Claim 2, alarm time.** The rule of `alarm_time_prediction_protocol.md`, unchanged, computed from
the pilot paths and saved before the test run. Reading unchanged: `T <= 800` means detection at
least 0.8 and median censored delay within 25% of `T`; `T > 1600` means detection below 0.5;
otherwise no claim.

**Reported.** Every cell, whatever it shows. A miss is reported as a condition on where the
prediction applies.
