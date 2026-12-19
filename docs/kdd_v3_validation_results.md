# V3 evidence-growth-optimal allocation: validation results (NEGATIVE)

Protocol `kdd_v3_protocol.md` incl. amendment A3 (depletion cap), both frozen before the grid. Grid: 24 configs, 60 reps/cell, seeds 71900000+1000*cell+rep; per-arm scores `kdd_v3_validation_grid_scores.csv`. The 200-rep head-to-head was NOT run: V3's best frozen score (0.129; detection 0.314, benign-burst exhaustion 0.369, no false alarms) is far below every tuned baseline already scored on validation seeds (V2 0.341-0.394, DE-CuSum@mix 0.425, V1 0.24) and V3's worst configs score -0.21.

Findings
1. The three assumed alternatives delta* in {0.1, 0.2, 0.3} give IDENTICAL results: the growth-priced decision depends on delta* only through a common factor, because g(q) is linear in q in the stake-limited regime.
2. **Theoretical observation (kept for the theory section).** With HT bound c/q the bet is stake-limited (lambda <= 0.4), so expected log-growth is nearly linear in q. A linear objective has no interior optimum: the unconstrained growth-minus-price rule is bang-bang and drains the budget early (smoke test: 10/10 paths exhausted, no alarms), because expected growth by itself does not value spreading acquisition across an unknown onset. Future-availability has to be imposed as a constraint (A3's depletion cap) or come from a hazard/onset prior; the cap did not rescue performance.
3. Mix-engine V3 is worse than SR-engine V3 (best mix 0.1 detection), repeating the engine dominance found earlier.

Verdict: V3 fails the proceed-criterion. No algorithm in the V1-V3 ladder beats the best tuned simple comparator (DE-CuSum-style pausing with the original engine, or a calendar reserve at generous budgets).
