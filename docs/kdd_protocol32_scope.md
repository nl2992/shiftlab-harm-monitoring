# Protocol 32 scope (draft, not frozen): when does paced pausing beat the calendar reserve? Demand-to-budget scope rule

Origin: ARIS Opus round 18 (2026-12-24), weakness W1 and the standing request for an operational scope rule. Post-hoc splits of existing archives show the HPP-minus-reserve sign changing with budget:

| later-episode detection, HPP minus reserve | 10% budget | 20% budget |
|---|---|---|
| constant delay, family A / C (reviewer recomputation) | +0.131 / +0.114 | -0.050 / -0.009 |
| Protocol 31, event order, A / C (our recomputation) | +0.028 / -0.033 | -0.088 / -0.110 |
| Protocol 31, pending-aware minus reserve, A / C | +0.104 / +0.126 | -0.169 / -0.179 |

The splits were made after seeing the results, so they are a hypothesis, not a finding. The hypothesis: HPP's advantage over the reserve depends on how much label demand the benign burst places on the budget, D/B (benign-burst demand in tariff units over the budget), and not on the budget as such. Nothing here is run or frozen; the one-cell pilot used to time the runner is not analysed.

## Question
Is there a demand-to-budget threshold above which HPP beats the calendar reserve on later-episode detection, below which the reserve is at least as good, and does the pending-aware variant (or HPP) win at high D/B under random delays? The answer becomes the "when to use HPP" rule against the reserve, with a decision table by D/B and delay.

## Design (varies D/B directly, which the earlier studies did only through the budget)
- Scenario `regime_harm` (`StreamSpec.benign_len`): a benign disagreement burst of `benign_len` events (rate 0.41) ending 200 events before the onset, then a transient harmful burst of 400 events (`harm="strong"`); `onset_frac = 0.75` (onset 1800 of n = 2400) so that bursts up to 1,600 events fit before the onset. `benign_len` in {0, 300, 600, 1000, 1600}; 0 is the no-burst control.
- Families A and C; budgets 5%, 10%, 20%; delays: constant 25, constant 100, geometric mean 100 and bursty mean 100 (event order for random delays; constant delay has identical orders). Cells: 2 x 3 x 5 x 4 = 120.
- Arms: hpp, hpp_pending, de, fixed_reserve (constants and engine as in the paper; no retuning).
- Replications: 400 per cell, fresh seed block above every earlier base (planned: 102,000,000 + 1000 * cell + rep). 120 x 400 x 4 = 192,000 arm-paths. Runtime about one hour on 8 workers (Protocol 31 took about an hour for 230,400).
- Realised demand ratio per stream: D/B = (sum over the benign burst of A_t * P_t) / B, with B the budget in tariff units, computed from the stream before any arm runs. Planned nominal ratios for family A (unit tariff): budget 5%: 0, 1.0, 2.0, 3.4, 5.5; 10%: 0, 0.5, 1.0, 1.7, 2.7; 20%: 0, 0.26, 0.51, 0.85, 1.4. Family C uses its own tariffs, so its realised ratios differ and are used as they come.
- Bins (fixed now): D/B = 0 (control), (0, 1], (1, 2], above 2.

## Power
Per-path standard deviation of the paired detection difference is about 0.48 (Protocol 18 and 31 archives). A bin pooled over three budgets, four delays and 400 reps holds on the order of 1,000 to 4,000 pairs, giving a 95% half-width of 0.015 to 0.03. The effects at stake (0.03 to 0.13) are larger than that. The above-2 bin is the thinnest (cells with budget 5% and benign_len 600 to 1600, and budget 10% with 1600); if it holds fewer than 1,500 pairs per family the analysis reports it as underpowered rather than pooling bins after the fact.

## Hypotheses (both families must meet each; paired bootstrap, 10,000 resamples, seed 1)
- H-S1 (HPP wins at high demand, constant delays 25 and 100): D/B above 2, later-episode detection HPP minus reserve, lower bound > 0.
- H-S2 (reserve at least as good at low demand, constant delays): D/B in (0, 1], HPP minus reserve, point estimate < 0 and lower bound < 0.05 (the reserve is not beaten by more than 0.05).
- H-S3 (monotone trend): the Spearman correlation between nominal D/B and the per-cell HPP-minus-reserve difference, pooled over families and constant delays, is positive with a bootstrap lower bound > 0 (cells resampled).
- H-S4 (random delays): at geometric and bursty mean 100 with D/B above 2, pending-aware minus HPP later-episode detection, lower bound > 0, and pending-aware minus reserve, lower bound > 0. This is the test of a delay term in the rule.
- H-S5 validity: 0 budget violations in every arm; pre-onset alarm rate at most 0.01 per arm (the earlier no-alarm gate counted single alarms in a calibrated test at level 0.05 and was too strict).
Secondary, reported either way: benign-burst exhaustion by bin; first-episode and single-episode detection by bin; the control bin (benign_len 0) cost of preservation; per-cell tables; detection time.

## Decision rule (frozen with the protocol)
- If H-S1, H-S2 and H-S3 are met in both families, the paper states the scope rule "HPP over a calendar reserve when benign-burst demand is at least about twice the budget; the reserve otherwise" with the measured crossover D/B read from the per-bin table, and the abstract may lead with the high-demand result.
- If H-S4 is met the rule adds the pending-aware variant for random delays at high D/B (the variant stays a variant otherwise).
- If any of H-S1 to H-S3 fails, the table is reported as a scope statement and the abstract keeps its present wording. Gates are not moved after results; generation defects found before reported results are logged as amendments.

## Out of scope here
The real-stream version of this test (tasks whose benign window carries at least twice the budget, with the reserve arm). The open problem is the task pool; EIA windows give demand well below budget in Protocol 30. Candidate sources and an outcome-free eligibility rule belong in a separate scoping step. Because this protocol is synthetic, the paper must say that the rule is validated on generated streams.

## Decisions needed before freezing
1. Replications per cell: 400 (default) or 600 to thicken the above-2 bin.
2. Add budget 2.5% to reach D/B up to 11 at the same `benign_len` (default no; 5.5 is already large).
3. Keep constant 25/100 as the primary delays for H-S1 to H-S3 (default yes), with the random delays only in H-S4.
