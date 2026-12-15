# Fair confirmatory comparison: gated HT versus uniform HT without a proxy

Frozen before any confirmatory run. The commit that adds this file precedes the commit that adds results.
Status of results to be: confirmatory for the stated endpoints, exploratory for everything else.

**Question.** Does disagreement gating beat uniform labelling without a proxy at a matched label budget, and how
does the advantage change with the disagreement rate? The registered comparison used a PPI comparator with a wider
support bound, and the no-proxy follow-up was exploratory (`uniform_ht_followup_*`). This repeats it on new streams.

## Generator (new, `scripts/run_fair_comparison.py`)
Chosen so that the disagreement rate and the harm per event vary separately. Events are i.i.d.; temporal structure
is Workstream 3. Per event: `A ~ Bernoulli(rho)`; the deployed policy under-acts on disagreements, so on a
disagreement `D = 5` if `y = 1` and `D = -1` if `y = 0`, with `y ~ Bernoulli(p)`; `D = 0` on agreements (FN 5, FP 1).
Mean excess per event is `rho * (6p - 1)`. Features are Student-t(5) and only price labels, as in the second generator.
3200 events, onset at 1600, monitor starts at 800 with validation events 400-799, as in `run_second_generator.py`;
`epsilon = 0.1`, `alpha = 0.05`; replays use `replay_gated` unchanged.

| Regime | rho | p before onset | p strong harm | p weak harm | p boundary null |
|---|---|---|---|---|---|
| sparse | 0.05 | 0.3333 | 0.8333 | 0.6333 | 0.5000 |
| low | 0.09 | 0.2593 | 0.5370 | 0.4259 | 0.3519 |
| medium | 0.25 | 0.2000 | 0.3000 | 0.2600 | 0.2333 |
| high | 0.40 | 0.1875 | 0.2500 | 0.2250 | 0.2083 |

p comes from the excess targets: 0.05 per event before onset, 0.20 after onset (strong harm, twice epsilon), 0.14
after onset (weak harm, secondary), 0.10 for the boundary null, via `p = (1 + excess / rho) / 6`, asserted to lie in
[0,1]. The table above is exact to four places and the script must reproduce it.

## Arms (same streams, coins, tariffs, budgets, support-bound rules)
1. `gated_ht_paced` (principal method).
2. `uniform_ht`: the same replay with every event treated as a disagreement (fixed rate `r`, bound `5/r + 0.1`).
Secondary, reported but not endpoints: `gated_ht_fixed`. Uniform PPI is not rerun (secondary comparator; registered
elsewhere). Timans GRAPA and Xu compositions are deferred and not claimed here.

## Cells and seeds
Budgets r in {0.02, 0.05, 0.10, 0.20}; regimes four; strong harm. Weak harm only at r in {0.05, 0.10}.
- Alternative streams: **66000000-66000299** (300 per cell).
- Stake-choice pilot (paths only, no monitor): 66200000-66200099.
- Null calibration, 2000 streams per cell: seeds 66100000-66101999, at the four primary cells
  (rho 0.05 and 0.40) x (r 0.05 and 0.20), under both the below-boundary null (excess 0.05) and the boundary null (0.10).
Seeds 58400000 series, 63200000 series and 64xxxxxx series are not reused.

## Endpoints (stated before running)
**E1, growth (confirmatory).** Held-out-stake ratio (stake per arm fixed from the pilot, see
`heldout_stake_growth_protocol.md`) of post-onset mean log-growth, gated over uniform, on the common prefix of the two
replays, bootstrap 10,000 resamples seed 20261215. Success at the sparse regime, r = 0.05: one-sided 97.5% lower bound
above 1.5. Secondary: the same at every cell, and the in-sample best-stake ratio.

**E2, detection (confirmatory).** At r = 0.05, strong harm, sparse regime: paired detection difference
(gated minus uniform, detected at or after onset) with the lower 95% paired bootstrap bound above 0, mean labels
within 10% of each other, and false alarms before onset not above 5% in the null cells.

**E3, high disagreement (non-inferiority).** At the high regime (rho 0.40), r = 0.05 and 0.10, strong harm: the lower
95% bound of the paired detection difference is above -0.05 (5 percentage points).

**Calibration.** Upper Clopper-Pearson 95% bound on the false-alarm rate at most 0.05 in each null cell. Under the
boundary null the bound exceeding 0.05 would be reported as a failure of the monitor, not tuned away.

**Reported for every cell, whatever happens.** Detection, median censored delay, labels spent against nominal
budget, growth ratios with intervals, ratios undefined when the uniform mean growth is not positive (reported as
undefined).

## Reading rules (from the plan's conditional tree)
- E1 and E2 met at the sparse regime: retain the central empirical claim against the no-proxy comparator.
- Gated wins at low rho and ties at high rho: report the regime dependence as the finding.
- Gated loses somewhere: identify support-bound inflation, limited disagreement information or too little budget.
- E1 fails at the sparse regime: the headline growth ratio is not presented as a general advantage.
- Deviation from the plan, stated here: harmful adaptation (a rise in disagreement rate) cannot be set at the high
  regimes without exceeding rho = 1, so it moves to Workstream 3's burst patterns; only localised harm is used here.
