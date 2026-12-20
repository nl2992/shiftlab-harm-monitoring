# Electricity UP: why hpp detects 0.056 against 0.963 for DE-CuSum

Source: `artifacts/kdd_raw/realprefix2.csv.gz` (protocol 5, task `c5b electricity:UP`, 40 reps) and one traced replicate (seed 89,516,000, delay 25, 10% budget).

**Result.** hpp does not run out of budget on this task. It spends 24–59% of it and keeps 94–99% at the prefix end. Detection is low because the pacing rate halves the labels bought inside a short, strong harm window.

**Stream.** The natural stream has 36,050 events. Disagreement rate by decile is 0.00, 0.40, 0.62, 0.85, 0.73, 0.36, 0.10, 0.06, 0.01, 0.05. The harm sits around natural events 4,300–5,550: 378 disagreements with mean cost 0.889 (null mean 0.1). The monitor needs most of those labels to cross the threshold in time.

**Traced rates.** In that window DE-CuSum buys 374 of 378 disagreements (mean q 0.99) and alarms at natural event 5,552. hpp buys 185 of 378 (mean q 0.51) and does not alarm. hpp's q on disagreements across the natural stream, by decile, is 0.28, 0.20, 0.09, 0.11, 0.23, 0.46, 0.46, 0.28, 0.44.

**Cause.** The pacing rate is remaining budget / (events left x recent disagreement mass). Mass jumps from about 0 to 0.4–0.85 at the start of the natural stream, and the rate assumes that mass lasts for the whole 30,000-event remainder. Harm that arrives as a short pocket inside a high-mass stretch gets half the evidence it needs.

**Candidate fix (not yet run).** Evidence-triggered acceleration: while the evidence statistic is rising and ON, lift q toward 1 until it falls back. This differs from the dropped burst trigger, which keyed on disagreement mass. Development: fresh seed block 90,000,000 on synthetic families A and C plus the real tasks. Because this task was diagnosed from the confirmatory data, the real-stream rerun is a second round on fresh seeds (91,000,000), reported as such.
