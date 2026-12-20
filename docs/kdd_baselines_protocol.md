# T11/T12/T13 protocol: matched baselines, held-out frontier, simplest algorithm. Frozen BEFORE any tuning or evaluation run: 2026-12-20

Aim: compare V2 with mechanism-matched alternatives under the same tuning budget, on a held-out frontier of late-episode detection against benign-burst exhaustion; decide whether the burst trigger stays in the final algorithm.

## Families (all SR engine, hard cap, drain=True, constant delay; 12 configurations each unless stated; grids in scripts/run_kdd_baselines.py)
de (DE-CuSum), v2, v2_noburst (kappa = 1e9, T13), de_linpace (DE-CuSum + horizon pacing), de_reserve (DE-CuSum + protected calendar reserve), de_pendcap (pending-label cap), fixed_reserve (calendar reserve), paced_gate (1 configuration, no knob). Uniform gating on the SR engine is the fixed gate of the earlier panels and is not re-tuned.

## Tuning (development seeds 89,100,000 + 1000*cell + rep, 60 reps per configuration and cell; family A, strong harm, onset 0.5, budget 10%)
Cells: benign_then_harm and benign_burst at delays 25 and 100. Per configuration: late detection = detection in benign_then_harm; exhaustion = benign_burst exhaustion; both pooled over the two delays.
Selection rule (fixed now): per family keep the Pareto-efficient configurations on (late detection up, exhaustion down) and carry up to three to held-out evaluation: maximum late detection, minimum exhaustion, and maximum (late detection - exhaustion). Every family has the same tuning budget (12 configurations x 60 reps x 4 cells, except paced_gate).

## Held-out evaluation (seeds 89,200,000 + 1000*cell + rep, 300 reps per selected configuration and cell; family A, strong harm, onset 0.5, budget 10%)
Cells: benign_then_harm, repeated_benign_then_harm, benign_then_silent (late episode) and benign_burst (exhaustion) at delays 25, 100, 200. Frontier point per selected configuration: late detection pooled over the three late scenarios and three delays; benign exhaustion pooled over the three delays. Hard-budget violations must be exactly 0.

## Hypotheses (modest, margin 0.03 on both axes; paired bootstrap over replicates, 95%)
H-B1 (competitiveness): no other family has a selected point that is 0.03-better than the best V2 point on both axes at once (V2 is not 0.03-dominated).
H-B2 (advantage on at least one frontier, the roadmap's target): the number of families all of whose selected points are weakly dominated by some V2 point within 0.03 (V2 det >= other det - 0.03 and V2 exh <= other exh + 0.03, with at least one axis better by > 0.03) is reported; the claim "V2 improves on tuned simpler alternatives" is made for the families where this holds.
H-B3 (T13): V2 and v2_noburst are equivalent if each family's best-J point is within 0.03 of the other on both axes; then the final algorithm drops the burst trigger (the simpler V2) and the paper describes pacing plus pausing.
Descriptive: every point with its CI, dev-vs-held-out shift, per-delay breakdown.

## Decision
H-B1 fails for some family: report that family as competitive with or ahead of V2 on the stated frontier and narrow the claims to the axes where V2 leads. H-B3 holds: the final algorithm is the trigger-free variant. No margin or rule is altered after the data are seen.
