# Protocol 33 scope (draft, not frozen): real-stream tasks with benign demand above the budget, with a reserve arm

Origin: ARIS Opus round 19 (2026-12-24). Protocol 32 shows (on generated streams) that HPP's advantage over the calendar reserve depends on the budget and on benign-burst demand D/B, where D/B is the benign window's demand in tariff units over the budget. The paper has no real-stream, multi-task test in the high-demand regime. This note records what an outcome-free search over the streams already built finds, and proposes designs. Nothing here is run or frozen. The scan below reads disagreement and paired-cost columns only (no arm outcomes).

## Feasibility scan (outcome-free)
Statistic: for each stream, the largest benign-window demand over a 10% budget, max over windows of 10%, 20%, 30% of the stream with mean paired cost at most 0.1, of (disagreements in the window) / (0.10 * n). Natural windows, no resampling.

| source | streams | max D/B at 10% budget | streams with D/B at least 1 |
|---|---|---|---|
| EIA, 57 balancing authorities (Protocol 30 pool) | 57 | 0.58 (CENT) | 0 |
| EIA, six regions (earlier studies) | 6 | 0.25 | 0 |
| OpenML tasks (Protocol 15 set) | 9 | 1.24 (eeg:C1) | 1 |
| Criteo attribution streams (recorded conversion timing) | 200 | 2.13 | 40 (27 of the `random` variant, 7 `stale`, 3 `dropfeat`, 3 `dropmost`; 27 campaigns; 8 at least 1.5) |

Reading: natural benign windows on the EIA and OpenML streams never reach the budget, because a 10%-of-stream window at a typical disagreement rate carries far less demand than a 10% budget. Only the Criteo streams, mostly through the `random` deployed-model variant (a degenerate deployed model whose disagreement rate is 0.3 to 0.7 at near-zero excess), reach D/B above 1. The 40 Criteo tasks already carry recorded conversion delays but their outcomes were seen in the planted-harm study (Protocol 27 era), so they are not independent evidence even on fresh seeds.

Exploratory only (post hoc, from the existing Criteo planted-harm archive, task-level bootstrap, D/B defined from the prefix demand there): HPP minus reserve in detection is +0.229, +0.174, +0.141 and +0.083 for D/B bins (0, 0.5], (0.5, 1], (1, 2], above 2 (131, 119, 69 and 6 tasks), and HPP minus DE-CuSum is -0.093, -0.082, -0.036 and -0.042. The reserve is weak on these streams at every demand level, so they do not test the crossover seen on generated streams.

## Designs considered
**A. Budget-scaled prefix with a demand dose on the existing real streams (recommended).** Reuse the Protocol 15 prefix design (a benign block with zero excess, scaled so its label demand is a chosen multiple of the budget) but vary the multiple: D/B in {0.5, 1, 2, 4} at budgets 5%, 10% and 20%, on every informative task already built (17 OpenML-set tasks from Protocol 15, 18 EIA regions of Protocol 30 with their own-window resampled prefix, and the 13 model-update tasks with a resampled benign pool), delays 25 and 100, arms hpp, de_cusum, fixed_reserve (plus hpp_pending as a secondary arm). The demand level is set by construction, as in the existing injected-prefix row, and is reported as such. This directly gives a real-stream, multi-task test of the Protocol 32 finding in each budget, with the real streams supplying the later change and the real label noise. Fresh seed block above 102,000,000. Cost: about the size of Protocol 30 per demand level (6,480 runs for 18 tasks at two budgets) times four demand levels and three budgets: on the order of 35 tasks x 4 x 3 x 2 delays x 3 arms x 30 reps, about 75,000 runs, roughly an hour or two.
**B. New natural sources.** Candidate sources with natural, benign, high-disagreement regime shifts (for example a benign model update with a large disagreement rate on airline delay, taxi demand, or network-traffic streams) require a download, a build script and an outcome-free eligibility rule (benign-window D/B at least 1, mean paired cost at most 0.1, full-feedback alarm at delay 0 on the later change). Downloads are pre-approved. Yield is unknown; the scan above suggests few natural windows reach D/B 1 unless the update is a large one. Time: a day or more.
**C. Criteo high-D/B subset with a fresh protocol.** 40 tasks with recorded delays and natural windows with D/B at least 1. The tasks were seen before, and the `random` variant is a degenerate model, so this supports plausibility, not independent confirmation.

## Proposed hypotheses for A (to be frozen)
- H-R1: pooled over tasks and over budgets 5% and 10%, at D/B 2 and 4, HPP minus reserve detection after the change, task-level bootstrap lower bound > 0 (at least 30 tasks).
- H-R2: at budget 20% and D/B 0.5, HPP minus reserve point estimate < 0 (the reserve is not beaten at low demand), replicating the generated-stream sign.
- H-R3: the dose-response: Spearman between D/B and the per-task HPP-minus-reserve difference is positive with a bootstrap lower bound > 0.
- H-R4: 0 budget violations, pre-onset alarm rate at most 0.01 per arm.
- Secondary: HPP minus DE-CuSum by D/B; budget left at the change; family-weighted estimate; per-family table; pending-aware arm.
The decision rule follows Protocol 32: confirmation of H-R1 to H-R3 lets the paper state the budget-and-demand rule on real streams; otherwise the table is a scope statement.

## Power
From Protocol 29 and 30: per-task SD of the paired detection difference is about 0.2 against DE-CuSum; with 35 tasks the half-width is about 0.066 for a pooled mean, and about 0.04 for pooling over four demand/budget cells per task only if the within-task repeats are treated as independent, which they are not (task-level bootstrap, so the effective sample is 35 tasks). The injected-prefix HPP-minus-reserve estimate at 5% on 17 tasks is +0.055 [-0.009, +0.176], with one task (eeg:C1) carrying the gain; effects of 0.05 are therefore at the edge of detectability at 35 tasks. If the true effect is 0.05 or less, a null result is likely and the paper should say that real streams at D/B 2 and 4 do not separate HPP from the reserve at this size.

## Decisions needed before freezing
1. Design A (recommended), A plus B, or C only.
2. Include the 13 model-update tasks in the pool (default yes, with their own resampled benign pool) or only the 17 prefix tasks and 18 EIA regions.
3. Demand levels and budgets as above (default), or add D/B 8.
