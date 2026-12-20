# KDD 2027 protocol (FROZEN at the commit that adds this file; edits afterwards are dated amendments)

Question: budget-constrained sequential monitoring under policy-induced changes in disagreement frequency. Three competing objectives: detection speed, coverage over horizon, hard budget cap.

## Hypotheses (primary)
- H1 (decision-gate, Phase 2): fixed/paced gating retains >=10pp detection OR >=1.5x delay advantage over tightly bounded uniform HT. If not, headline growth claims are reframed as comparison-specific.
- H2: fixed and paced gating show a coverage-vs-delay trade-off against front-loaded, uniform-temporal, and fixed-reserve baselines. If a simple baseline removes it, reassess novelty.
- H3 (confirmatory, frozen candidate vs strongest validation-selected comparator): +10pp detection, or 1.5x faster delay at comparable detection and expenditure; coverage >=90% in registered burst regimes; <=3pp detection loss in secondary regimes; 0 hard-budget violations; null false alarm upper CP bound <= alpha-consistent.
All thresholds are PROPOSED criteria, not results. Failure of H3 means no algorithmic-superiority claim.

## Seed blocks (disjoint from all prior: 58400000, 63200000, 66000000, 68000000 series and UNSW/Gas runs)
- development: 70000000-70099999
- validation (candidate selection): 71000000-71099999
- calibration (null, >=5000 paths/primary null config): 72000000-72099999
- confirmatory (opened once, after candidate freeze): 73000000-73099999
- scalability/misc: 74000000-

## Design
Generators: >=2 independently designed families (existing fair-comparison generator; existing Markov-clustered temporal generator; new benchmark generator to be added with separate disagreement and harm controls).
Scenarios: stable null, benign burst, silent deterioration, harmful burst, transient burst, recurring bursts, gradual deterioration.
Core grid (limited start): horizon 2400; base disagreement 0.08; post-rate {0.12,0.25,0.41,0.60}; onset {25,50,75}%; budget {2,5,10,20}%; harm {weak,moderate,strong}; {transient,persistent}; 500 reps/selected cell. Expand only after mechanism identified.
Complications (Exp C): delays 5/25/100; variable tariffs; multiple interventions; uncertain disagreement rate; small remaining budget; informative/uninformative proxies. Random delay / MNAR only claimed valid if construction handles them.
Metrics: detection prob, censored delay (common censoring horizon, no both-detect conditioning), coverage, early budget exhaustion, cumulative excess harm before alarm, expenditure, false-alarm prob.
Controls: same stream, evidence engine, hard cap, null, alpha, delays; paired randomization; no test-set tuning of competitors.

## Comparators
Tight uniform HT; fixed gating; past-paced gating; front-loaded; uniform temporal; fixed gating + protected reserve; gated GRAPA; gated SR/CUSUM / started mixtures; DE-CuSum-style acquisition (different false-alarm notion; documented); full feedback (reference).

## Algorithm ladder and selection
V1 reserve-aware gating -> V2 two-timescale -> V3 evidence-growth-optimal. Reserve fractions and hyperparameters chosen on validation seeds only. Freeze ONE candidate before opening confirmatory seeds. If nothing beats the simple reserved-budget comparator, drop the superiority claim. If it beats uniform but loses to gated GRAPA, main hypothesis fails.

## Decision gates (from roadmap response matrix)
budget exhaustion worsens -> tighten reserve, no dominance claim; coverage up but slower -> evidence-triggered acceleration; wins only strong/persistent -> narrow claim; wins only late onset -> check calendar reserve; wastes labels on benign bursts -> separate opportunity from harm evidence; ties fixed reserve -> remove complexity; false-alarm control fails -> suspend efficacy comparisons.
