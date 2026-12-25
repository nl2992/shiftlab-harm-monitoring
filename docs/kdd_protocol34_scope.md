# Protocol 34 scope (draft, not frozen): HPP against a tuned calendar reserve under random onset

Origin: ARIS Opus round 20 (2026-12-25), weakness W1. The reserve arm in Protocols 28 to 33 is fixed at reserve fraction 0.5, released at 0.6 of the horizon. In the generated streams (n = 2400, onset at 0.75 n, benign burst ending 200 events before onset) release falls at event 1440, inside every benign burst of 300 or more events, so the reserve is released into the burst. In Protocol 33 the prefix ends at (m b / 0.41) n, always before release, and the cells where it ends latest (0.49 n) are the cells where the reserve leads. HPP minus reserve therefore mixes two things: the budget regime and the reserve's release time. Nothing here is run or frozen.

## Question
Does HPP detect a later regression at least as often as a calendar reserve whose two constants are tuned on separate seeds, when the onset position is not known to either arm? A reserve needs a release time; HPP needs only the horizon and the budget.

## Design
**Generator (primary).** Scenario `regime_harm` of Protocol 32, families A and C, strong harm of 400 events. New factor: onset fraction in {0.50, 0.75, 0.90}; the benign burst ends 200 events before onset and has length in {0, 600, 1000}. Budgets 5%, 10%, 20%. Delays constant 25, constant 100, geometric 100 (event order). 3 x 3 x 3 x 3 x 2 = 162 cells. Arms: hpp, de_cusum, and a reserve grid of reserve fraction in {0.3, 0.5, 0.7} x release fraction in {0.4, 0.5, 0.6, 0.7, 0.8}, 15 reserve arms. Same engine, hard cap and drain for every arm. Outcome: alarm at or after onset.

**Tuning block (development seeds 104,000,000 + ...; 100 reps per cell).** The tuned reserve is the single (reserve fraction, release fraction) pair with the highest mean detection pooled over all 162 development cells, chosen once and frozen before the held-out run. It does not see the onset fraction, because a deployed reserve does not. The held-out run (seeds 105,000,000 + 1000 * cell + rep; 250 reps per cell) uses only this pair for the primary comparison.

**Hindsight reserve (reference, not a gate).** For each held-out cell, the best of the 15 reserve arms. This knows the onset and is selected on the evaluation data, so it is biased upward; it is reported as the ceiling a calendar can reach, and HPP minus it is expected to be negative.

**Secondary real-stream part.** The 35 tasks of Protocol 33 with the same reserve grid on cells (budget 5% with demand 2 and 4 times the budget; 10% with 1 and 2; 20% with 1), delays 25 and 100, 20 reps, seeds 106,000,000 + .... The tuned pair is the one chosen on the generated development block, applied unchanged.

Size: about 162 x 250 x 17 = 690,000 generated arm-paths (2 to 3 hours on 8 workers) plus 275,000 development paths and about 120,000 real-stream paths.

## Proposed hypotheses (to be frozen)
- **H-T1 (primary):** HPP minus the tuned reserve in detection after onset, pooled over cells with a burst (length 600 or 1000) at budgets 5% and 10%, family-weighted, cell-level bootstrap lower bound > 0 in each family.
- **H-T2:** the same pooled over all 162 cells has a lower bound above -0.02 (HPP is not worse than a tuned reserve overall, including no-burst cells and 20% budget).
- **H-T3 (non-inferiority to the hindsight reserve):** HPP minus the hindsight-best reserve, pooled over all cells, has a lower bound above -0.05.
- **H-T4:** 0 budget violations; pre-onset alarm rate at most 0.01 per arm.
- Secondary, reported either way: the grid of HPP minus reserve over all 15 reserve settings (fraction of settings HPP beats), HPP minus tuned reserve by onset fraction and budget, budget left at onset, and the real-stream part with task-level bootstrap.

## Decision rule
H-T1 to H-T4 all met: the paper adds that HPP detects more often than a tuned calendar reserve without knowing the onset, and the abstract line on the reserve is revised to the tuned comparison. H-T1 met but H-T2 or H-T3 not met: the paper states the regime where it leads (cells reported) and keeps the current scope statements. H-T1 not met: the table goes to the appendix as a scope statement and the abstract is unchanged. Gates are not moved after results; defects found before reported results are logged as amendments.

## Risks
A reserve tuned to release near 0.7 to 0.8 of the horizon may match HPP when onset is at 0.75 and 0.90, which would make H-T1 fail in part of the grid; the onset-fraction split will show that. The tuned pair is chosen on pooled data, so it favours the most common onset position in the grid. The real-stream part inherits the injected-prefix design of Protocol 33.

## Decisions needed before freezing
1. Reserve grid as above, or a denser one (adds runs, no change in gates).
2. Onset set {0.50, 0.75, 0.90} (default), or add 0.60 and 0.85.
3. Pooled tuning over all cells (default), or tuning per budget.
4. Include the real-stream part (default yes).
