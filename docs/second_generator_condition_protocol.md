# Where does the gain prediction hold? Test of a condition on fresh streams

Written after the first second-generator run (seeds 64200000-64200099) and before this one.
Exploratory.

**Observed first.** On both generators, the per-stream-stake gain was within 15% of `q/r` in the
cells where the pilot alarm-time rule put the gated alarm inside the window (`T <= 1600`): 9 of 9
on the second generator, 7 of 8 on the first generator's fresh block.

**Condition under test.** On the second generator, the cells with gated `T <= 1600` in the already
saved `outputs/second_generator/predictions.csv` (not regenerated): G at 0.05/0.10/0.20, H at
0.10/0.20, J at all four budgets. Nine cells.

**Test.** Fresh seeds 64300000-64300099, everything else unchanged.

**Pre-stated reading.** The condition holds if the per-stream-stake gain is within 15% of `q/r` in at
least 8 of the 9 cells. All 16 harm cells are reported with both estimators.
