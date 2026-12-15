# EIA prospective evaluation: protocol

Frozen before any monitor or injected-harm analysis is run on the prospective streams. The only things seen are the outcome-free build facts
in `eia_prospective_build_report.json` (event counts, disagreement counts, consistency checks). Extends `eia_real_data_validity_protocol.md`
Section 8 (prospective clock); no code or parameter of that protocol is changed.

## Data and provenance (including a gap in the earlier record)
- **Base snapshot.** The registered snapshot (`EBA.zip` retrieved 2026-10-20, SHA-256 `3a6143c4...1936f`) is **not on disk**. The frozen streams in
  `outputs/eia_paired_reserve_20261213` were built from a later local snapshot, SHA-256 `074c0004b2268a41fa86472a794169701afe0ca5acdf1a0b8a01b89b96008c8a`
  (retrieved 2026-12-13; the stream manifest records `is_registered_snapshot: false`). The earlier real-data validity results therefore rest on that
  December snapshot, not on the registered file; that is a reproducibility gap in the existing record, stated here and not hidden.
- **New data.** `EBA_prospective.zip`, pulled 2026-12-15T03:21:49-03:22:01Z, 710,892,932 bytes, SHA-256 `ea9ac4b426e85fba620393f931dde0eec97067e4e16e72d8581096f3a2c26070`.
- **Merge rule.** Every hour up to the freeze cutoff 2026-10-19T17:00Z comes from the December-13 snapshot; only hours after the cutoff come from the new
  snapshot. Policy fits, `tau`, simulation and windows are the frozen code, unchanged (`scripts/build_eia_prospective.py`; only the stream end is extended).
- **Prospective status.** The registered freeze was 2026-10-27 and the registered data ran to 2026-10-19; every hour after 2026-10-19T17Z first appears in a
  pull made after the freeze. Pull order is the guarantee; real-time availability is not (EIA revises, publication times are unknown).
- **Consistency check (passed before this protocol).** Rebuilding with the extended end reproduces the frozen CISO (6,954 events) and ERCO (6,810 events)
  2026 streams exactly: event times, paired costs and frozen-policy predictions equal.

## Outcome-free facts seen before freezing
Prospective events: CISO 1,283 (2026-10-19 18:00Z to 2026-12-14 07:00Z), ERCO 1,332 (to 2026-12-14 05:00Z). **Natural disagreements: 0 in both.**
So in the unmodified prospective stream the two policies take the same action at every hour. Every paired cost is exactly zero.

## Consequences stated in advance
- **Null (random-orientation), registered cells.** With no disagreements no label can be queried and no evidence accrues. A zero false-alarm count here
  is guaranteed by construction and is **not evidence of calibration**; it is reported as vacuous.
- **Unmodified streams.** The deterministic full-feedback verdict is no harm; any monitor alarm would be a false alarm. Expected alarms: zero.
  Also vacuous as a power test.
- **Positive control (the only informative analysis).** The registered injected under-procurement (`eia_injected_harm.py`, band selected from the 2024
  rehearsal stream) at onsets 25%, 50%, 75% of each prospective stream, descriptive, 200 replicates per cell, the registered monitor panel and budgets.
  It creates disagreements by flipping deployed actions inside the frozen margin band and is evaluator-injected, not observed harm.

## What this can and cannot show
Can show: whether the registered monitors, with frozen policies and frozen thresholds, still detect injected under-procurement on hours that did not exist at the
freeze, and at what delay and label cost. Cannot show: anything about natural prospective harm (none, no disagreements), calibration under natural
disagreement, or that the policy pair is harmless beyond "no disagreements in about 53 days". The expected conclusion is that the prospective window is
too quiet to be informative about naturally occurring harm.

## Reporting
Per analysis: the table from the registered functions on the two prospective paths, the vacuity statements above, and the frozen-policy disagreement counts. No
parameter is retuned. Results that cannot support a claim are labelled as such, and no prospective-validation claim of calibration or of natural harm detection is made.
Registered analysis code is reused as is (`collect_paths`, `null_analysis`, `unmodified_analysis`, `injected_analysis`); coin streams depend on path index and length
so they differ from the registered run's.

## Provenance correction (added 2026-12-15 after the results, before any claim was drawn; the frozen text above is unchanged)
The statement above that earlier real-data results "rest on that December snapshot" is stronger than what was checked. What is known: the local streams were built from the 2026-12-13 snapshot; their disagreement counts (CISO-2026 150; the
other paths 1-13 including the 2024 rehearsal) match the registered results' counts; their stream hash `f248541a...` differs from `streams_sha256` `bcb3bcbe...` in `eia_real_data_validity_freeze.json`, which may reflect serialisation or a different
snapshot and was not resolved. The registered October file is not on this machine; the user may still hold it. The consistency check proves only that the prospective build reproduces the Dec-13 streams.
