# EIA prospective evaluation: results (uninformative)

Protocol `eia_prospective_protocol.md` (frozen at 72f555a); runner `scripts/run_eia_prospective.py`; build `scripts/build_eia_prospective.py`;
tables in `eia_prospective_results/`. Registered analysis code reused unchanged on two prospective paths: CISO (1,283 hourly events) and
ERCO (1,332), 2026-10-19T18Z to 2026-12-14.

## What happened
- **Null (random orientation), 1,000 replicates per cell, 4,000 for reruns:** 0 alarms in every cell; largest exact upper bound 0.3%;
  decision file `null_passes: true`, no failing cells. **Vacuous.** Both paths have 0 natural disagreements, so the gated arms spend 0 labels and cannot
  accumulate evidence. The uniform arm (`ungated_ht`) queries 23 to 260 labels per replicate (budgets 0.02 to 0.20) but every paired cost is 0, so it cannot alarm either. This does not test calibration.
- **Unmodified streams, 200 replicates:** alarm probability 0 in all 32 rows; full-feedback verdict no alarm. Agreement with the deterministic verdict is trivially 100%.
  Vacuous for the same reason.
- **Injected under-procurement (positive control), onsets 25%, 50%, 75%, 200 replicates:** the registered injection (band chosen from the 2024 rehearsal
  stream) flipped **0 actions in CISO at every onset and 6 in ERCO at the 25% onset only**; post-onset injected mean excess 0.000, and 0.024 for ERCO at 25%
  (the monitors' tolerance is 0.1). Detection rate 0 for every arm and budget, including full feedback. Pre-onset alarm rate 0. **The control has no harm to detect, so it does not test power either.**

## Reading
The prospective window (late October to mid December) is quiet: the frozen policies agree at every hour, and the 2024-derived injection band finds no
hours in it. Nothing in this window can validate or invalidate a detection claim. It is not evidence that the monitors work on new data, and it is not
evidence that they fail. By the protocol's reading rules the null, unmodified and injected analyses cannot support any prospective claim. The prospective
tick is therefore recorded as **run, uninformative** and no claim from it enters the manuscript beyond the following facts: the policy pair produced no
disagreement in 53 days after the freeze, and the monitors raised no alarm.

## What would make it informative
Hours with demand near or above the 90th-percentile threshold (summer peak, 2027) or a different respondent whose policies disagree more. That needs
a later pull and a new protocol; it is outside this loop. The frozen-snapshot provenance gap (registered October archive not on disk; December-13 snapshot used)
is stated in the protocol and carries into the claim register.
