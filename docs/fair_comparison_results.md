# Fair confirmatory comparison: results

Protocol `fair_comparison_protocol.md`, frozen at 2bb8c6e before the run; harness commit b568b74. Alternative streams
66000000-66000299, 300 per cell, strong harm in all 16 cells, weak harm at r = 0.05, 0.10. Per-cell table:
`fair_comparison_alt_summary.csv`. Raw per-stream rows are in `outputs/fair_comparison/alt_streams.parquet` (gitignored).
Endpoints E1-E3 are confirmatory as pre-stated; everything else is descriptive. Null calibration is reported in the last section.

## Endpoints

| Endpoint | Pre-stated bar | Result | Met |
|---|---|---|---|
| E1 growth, sparse, r = 0.05 | one-sided 97.5% lower bound of held-out-stake ratio > 1.5 | ratio 17.5, lower bound 14.4 (predicted 20.3) | yes |
| E2 detection, sparse, r = 0.05 | paired difference lower 95% bound > 0; labels within 10%; no false-alarm excess | gated 0.487, uniform 0.000, difference 0.487 (lower 0.440); labels 108 vs 115 (6% apart); 0 of 300 alarms before onset in both arms | yes, calibration part pending |
| E3 non-inferiority, high regime, r = 0.05 and 0.10 | lower 95% bound of detection difference > -0.05 | +0.023 (lower +0.007) and +0.037 (lower +0.013) | yes, but see below |

E3 is met trivially: both arms detect almost nothing there (gated 3% and 6%, uniform 1% and 2%). The data cannot say
whether gating is as good as uniform in that regime, only that neither detects 2x-epsilon harm with these budgets.

## Operating-region map (strong harm; ratio = held-out-stake growth ratio, gated over uniform)

| Regime (rho) | r = 0.02 | r = 0.05 | r = 0.10 | r = 0.20 | Detection gain (gated - uniform), r = 0.05 / 0.10 / 0.20 |
|---|---|---|---|---|---|
| sparse (0.05) | 18.7 (pred 20.3) | 17.5 (20.3) | 10.0 (10.2) | 4.9 (5.1) | +0.49 / +0.54 / +0.47 |
| low (0.09) | 9.0 (11.1) | 10.9 (11.2) | 10.2 (10.3) | 5.6 (5.1) | +0.15 / +0.40 / +0.38 |
| medium (0.25) | 4.4 (5.0) | 4.3 (4.0) | 3.5 (4.0) | 4.0 (4.0) | +0.03 / +0.02 / +0.09 |
| high (0.40) | 35.6* (5.0) | 2.3 (2.5) | 2.5 (2.5) | 2.4 (2.5) | +0.02 / +0.04 / +0.03 |

*Uniform growth is near zero at r = 0.02 in the high regime, so that ratio has no usable interval.

## Reading
- Growth: the held-out-stake ratio is within 20% of q/r in 15 of the 16 strong-harm cells (largest errors: low r = 0.02, -19%;
  sparse r = 0.05, -14%). The exception is high r = 0.02, where uniform growth is near zero and the ratio (35.6 against 5.0)
  is not meaningful. The advantage in evidence growth falls with the disagreement rate as predicted, from about 17x at 5%
  disagreement to about 2.4x at 40%.
- Detection: the advantage in power is large only where disagreement is sparse (0.05-0.09) and the budget is at least 5%;
  at 25-40% disagreement it is within a few points of zero. Growth ratios of 2-4x there do not translate into
  detection here because absolute detection is low (at most 13%).
- Label spending: the gated arm underspends its nominal budget whenever q saturates (sparse and low regimes at
  r >= 0.10: 119 vs 233-471 labels). The advantage at "matched budget" is therefore partly an advantage at far lower spend.
- Weak harm (0.14 per event, 1.4x epsilon) is essentially undetectable at 5% and 10% budgets (gated <= 2%); growth ratios are
  undefined because uniform growth is not positive. This is a low-power regime, reported, not omitted.
- Pre-onset alarms in the alternative streams: gated 0-1 of 300 per cell, uniform 0-1 (below the 5% level; the
  proper test is the null run).

## Not claimed
Anything about harmful adaptation (moved to Workstream 3), serial dependence or delays (i.i.d. events here),
the PPI comparator, or natural harm. The detection results are for one generator and one harm size.

## Null calibration (seeds 66100000-66101999, 2,000 streams per cell, both arms)
Table: `fair_comparison_null_summary.csv`. Four primary cells (sparse and high regimes, r = 0.05 and 0.20), under the
below-boundary null (excess 0.05) and the boundary null (excess 0.10); an alarm anywhere in the stream counts.

- False alarms per 2,000: gated 0-13, uniform 0-14. Worst cells: high regime, boundary null, gated r = 0.05 (13, rate 0.65%, upper 95%
  Clopper-Pearson bound 1.11%) and uniform r = 0.20 (14, 0.70%, upper 1.17%).
- All 16 cell-arm rows have an upper bound at most 1.2%, well under the declared 5%. The criterion is met with margin; the
  monitor is conservative at these cells, as expected for a mixture of stakes with a Ville threshold of 20.
- E2's calibration condition (no false-alarm excess) is met. The gated arm has more false alarms than uniform in the high
  regime at r = 0.05 (13 against 2), still far inside the bound; both are rare.
