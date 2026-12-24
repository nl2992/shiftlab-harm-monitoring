# Protocol 31 (FROZEN before any reported run; scoping text retained): random-delay head-to-head against the calendar reserve

Origin: ARIS Opus rounds 16 and 17 (2026-12-24). Event-order random delays are the setting the validity theorem covers and the setting of the title. In the existing random-delay study (Protocol 18, 14,400 paths per family and order) the calendar reserve detects more than HPP in event order, while the pending-aware variant of HPP has no reserve arm in its archive. Frozen 2026-12-24 after a one-cell, three-replication pilot that checked only that the runner executes (12 rows, not analysed).

## What the current evidence says (event order, paired, pooled over the 12 delay and budget cells; intervals recomputed from the Protocol 18 archive)
| comparison | family A | family C |
|---|---|---|
| HPP minus reserve, later-episode detection | -0.042 [-0.068,-0.014] | -0.076 [-0.103,-0.048] |
| HPP minus reserve, single-episode detection | -0.085 [-0.111,-0.061] | -0.090 [-0.116,-0.064] |
| HPP minus DE-CuSum, later-episode detection | +0.083 | +0.120 |
| pending-aware minus HPP, later-episode detection (Protocol 28 archive) | about +0.111 | about +0.161 |
| HPP benign-burst exhaustion / reserve (A) | 0.44 / 0.63 | |

Rough implied gap if the pending-aware gain carries over: pending minus reserve about +0.07 (A) and +0.085 (C) later-episode. This is an extrapolation across two archives and is what the study tests.

## Question
Under random delays in event order, does the pending-aware variant (`DELinearPacePending`) detect later regressions at least as often as the calendar reserve while keeping the budget the reserve spends on benign bursts, and does it hold its advantage over DE-CuSum at geometric mean 100, the cell where HPP's gain over DE-CuSum is not separated from zero?

## Design
- Same generators, scenarios and delay mechanisms as Protocol 18: families A and C (`harm="strong"`, n = 2400); scenarios benign_then_harm, harm_recover_harm, harmful_burst, benign_burst; delay mechanisms geometric, bursty, tariff-dependent; mean 25 and 100; budgets 10% and 20%; orders event (primary) and reveal (secondary).
- Arms: hpp, hpp_pending, de_cusum, fixed_reserve (all SR engine, hard cap, drain). No retuning of any arm; constants as in the paper.
- Fresh seed block: base 101,000,000 + 1000 * cell + rep (changed from the scoping draft's 99,996,000 to guarantee no overlap with Protocol 30 jobs; decided before any run). 192 cells.
- Replications: 300 per cell (as Protocol 18). 4 scenarios x 12 cells x 300 = 14,400 paths per family and order per arm; 4 arms x 2 families x 2 orders = 230,400 arm-paths. Runtime to be timed on a one-cell pilot (pilot output not used in analysis).
- Script `scripts/run_kdd_p31.py` (copy of `scripts/run_kdd_randdelay.py` with the pending-aware arm added); analysis `scripts/analyze_kdd_p31.py` (paired bootstrap, 10,000 resamples, seed 1; companion with `--cluster`). Gate computations are in the script and fixed with this commit.
- Decisions: 300 replications per cell; two-mode framing on a full pass; companion bootstrap in the same freeze.

## Power
Per-path standard deviation of the paired detection difference is 0.48 (A) and 0.49 (C) in the Protocol 18 archive. At 300 reps per cell and 12 cells there are 3,600 pairs per family and scenario, so the normal-approximation half-width of the 95% interval is 1.96 * 0.48 / sqrt(3600), about 0.016 (the archive's own intervals are wider because it holds fewer pairs). The extrapolated effect (+0.07 to +0.085) exceeds it by a factor of four, so a true effect of +0.03 would still be excluded from zero with power above 0.9. Cell-level heterogeneity (SD of cell means 0.13 to 0.15) does not change the pooled interval but is reported per cell.

## Hypotheses (event order, both families must meet each)
- H-P1 later-episode detection, pending minus reserve: lower bound > 0.
- H-P2 single-episode detection, pending minus reserve: lower bound > -0.03.
- H-P3 benign-burst exhaustion at 10%, pending minus reserve: upper bound < 0, and pending exhaustion at most 0.15 absolute at constant-equivalent cells (tariff-dependent mean 25).
- H-P4 later-episode detection, pending minus DE-CuSum: lower bound > 0 in the pooled data and point estimate > 0 in the geometric-mean-100 cells.
- H-P5 0 budget violations and 0 pre-onset alarms in every arm.
Secondary, reported either way: reveal order; HPP minus reserve (replication of -0.042 and -0.076 on fresh seeds); per-cell table; detection time.

## Promotion rule (frozen with the protocol)
The pending-aware variant is presented as the random-delay mode of the method (two modes: HPP for constant or near-constant delay, pending-aware for random delay) only if H-P1 to H-P5 are all met in both families. The earlier constant-delay promotion test (missed margin) is unchanged and stays in the appendix. If any hypothesis is not met the variant stays a variant, the head-to-head table is added to the results section as a scope statement, and the abstract keeps the present wording. Gates are not moved after seeing results; generation defects found before reported results are logged as amendments.

## Companion analysis (no new data, same freeze commit)
Interconnection-clustered bootstrap and leave-one-interconnection-out for the Protocol 30 EIA regions (HPP minus DE-CuSum and HPP minus reserve, detection after the change). Frozen mapping: Western = AVA, BPAT, CHPD, DOPD, NWMT, PACE, PACW, SCL; Texas = ERCO; Eastern = AECI, CPLE, HST, JEA, SCEG, SE, SOCO, TAL, TEN. With three clusters the interval is sensitivity only and is reported as such; the task-level bootstrap stays the primary interval. The 13 earlier tasks join the pooled version with their own cluster labels (US48, PJM, MIDA, MIDW, MISO: Eastern; TEX: Texas; non-EIA tasks: one cluster per dataset).

## Not in this protocol
A real-stream study of tasks whose benign window carries at least twice the budget in label demand (the regime in which the budget mechanism applies). Candidate sources and an outcome-free eligibility rule (window demand over budget at least 2, full-feedback alarm at delay 0, no arm outcomes used) belong in a separate Protocol 32 scope; the task pool is the main open question (EIA windows give demand well below budget in Protocol 30).


## Results (run 2026-12-24; raw `docs/kdd_p31_raw.txt`, `docs/kdd_p31_cluster_raw.txt`; archive `artifacts/dev/p31.csv`)
230,400 arm-paths, 0 budget violations. Event order, pending-aware minus reserve, later-episode: A -0.033 [-0.051,-0.015], C -0.026 [-0.045,-0.007]; single-episode A -0.168, C -0.164; exhaustion at 10% 0.057 / 0.044 against 1.000 for the reserve (a released reserve counts as exhausted). Pending-aware minus DE-CuSum later-episode +0.116 / +0.182 pooled, negative at geometric mean 100 (-0.078 A, -0.160 C). HPP minus reserve replicates (later -0.030 / -0.071; single -0.079 / -0.113). Reveal order: pending-aware minus reserve later-episode +0.084 / +0.147.
Gates: H-P1 NOT MET, H-P2 NOT MET, H-P3 MET, H-P4 NOT MET, H-P5 NOT MET (0 violations; pre-onset alarms: 2 DE-CuSum, 1 reserve, 2 HPP, 2 pending-aware, against the frozen requirement of none). Promotion rule: not promoted; the pending-aware variant stays a variant.
Companion (interconnection-clustered, three clusters, sensitivity only): HPP minus DE-CuSum 18 regions mean +0.053 [+0.039,+0.108], pooled 31 +0.060 [+0.006,+0.136]; leaving out one interconnection gives +0.068 (East), +0.050 (Texas), +0.046 (West). HPP minus reserve 18 regions -0.087 [-0.217,+0.325].
