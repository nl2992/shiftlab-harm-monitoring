# U15 manuscript-level overlap audit (2026-12-20)
Scope: `.tex` and `.md` files of the sibling repositories (shiftlab-harm-budget, harm-budget, shiftlab-label-cost, shiftlab-rbdp, shiftlab-rbdp-v2, rbdp-v3, shiftlab-failure-atlas), searched for this paper's own terms. Counts are files with at least one match.

| term | harm-budget (x2) | label-cost | rbdp (x3) | failure-atlas |
|---|---|---|---|---|
| horizon pacing | 0 / 0 | 0 | 0 / 0 / 0 | 3 |
| pacing | 9 / 4 | 20 | 0 / 1 / 1 | 11 |
| benign burst, audit capacity, paced gating, calendar reserve | 0 | 0 | 0 | 0 |
| DE-CuSum | 0 / 0 | 4 | 0 | 0 |
| budget exhaustion | 4 / 1 | 12 | 1 / 1 / 1 | 1 |
| hard cap | 1 / 0 | 4 | 0 | 2 |
| later or second episode | 4 / 1 | 0 | 0 | 0 |

**Reading.** (1) *Horizon pacing in failure-atlas* is the finite-horizon packing bound and an LRMD start-prior note; it concerns label counts in a certificate, not a budget rate. (2) *Pacing in label-cost* is a disagreement-rate pacer (DisagreementPacer; the "P3 rate") that spends labels over a monitoring horizon to cut label cost at matched detection after a promotion decision; its docs name DE-CuSum as a comparator. It shares the rate idea with Sec. 3 (our paper states the idea is not new and cites budget pacing in advertising). The question differs: label-cost minimises spend for a single settled decision, this paper keeps capacity for a later regression across episodes. (3) *Later or second episode* in harm-budget refers to K-episode reversible promotion; the quantity is promotion harm, not detection after a benign burst. (4) *Datasets*: Gas Sensor, UNSW-NB15 and EIA are shared with siblings and are not counted as independent application families; the manuscript already says so. The Criteo attribution data (protocol 7) is also a stream of shiftlab-harm-budget (click prediction, derived 0/1 loss vectors of an incumbent and a challenger, one of seven benchmark streams); the tasks here differ (conversion-bid decisions, conversion timing, hard-capped monitoring) but the dataset is shared, so Criteo is likewise not counted as an independent application family relative to that sibling. (The first version of this audit said no sibling used it; the keyword scan showed otherwise.)

**Actions for the manuscript.** (a) Keep the sentence that the pacing rate is not claimed as new; add that earlier work in the same line of research paces labels over a monitoring horizon for cost, anonymised under the KDD double-blind rule. (b) Keep every real-data claim scoped to this paper's own protocols; do not pool with sibling results. (c) Keep the disclosure that the evidence engine and disagreement-gated acquisition are inherited. (d) Concurrent-submission check: no sibling manuscript contains this paper's burst-depletion setting, its hard-capped multi-episode benchmark or its horizon-paced pausing results, so the contribution does not duplicate a sibling's. A line-by-line read of the five sibling manuscripts by the authors before submission remains the final check.
