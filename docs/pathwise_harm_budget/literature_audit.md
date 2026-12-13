# WP2 prior-art audit: allocating a label budget over time for sequential harm monitoring

HKUSTDial `deep-research`, scoped mode, 2026-12-13. Perspectives (change detection with
observation control; anytime-valid active labelling; online resource allocation; importance
weighting in betting) were searched serially, not by parallel agents. Every citation below was
retrieved and checked against its title, authors and abstract (grade VERIFIED unless noted).
Claims about content are at abstract level; no theorem is quoted from a full text.

## Research questions

- **RQ1.** Which methods allocate a limited observation or sampling budget over time in
  sequential change detection or testing?
- **RQ2.** Which anytime-valid methods adapt label or query probabilities under a budget, and
  is any budget pathwise rather than in expectation?
- **RQ3.** Which online resource-allocation results give primal-dual or reserve rules that a
  reserve-and-dual label allocator would reduce to?
- **RQ4.** Is the trade-off "a lower sampling probability inflates the importance-weighted
  support bound of a betting e-process" analysed anywhere?

Our setting, for the "differs" column: a paired, disagreement-gated decision-harm
e-process; a pathwise (almost sure) dollar cap; time-varying label tariffs; a finite horizon;
a support bound `M/q + eps` that depends on the query rate; no parametric post-change law.

## RQ1: observation control in change detection and sequential testing

| Work | What it does (abstract level) | Where our setting differs |
|---|---|---|
| Banerjee & Veeravalli, *Data-Efficient Quickest Change Detection with On-Off Observation Control*, arXiv 1105.1361 (Sequential Analysis 2012) | Bayesian on-off control trading delay against observation cost (DE-Shiryaev) | Known pre/post-change laws; cost is a fraction of observations in expectation, not a dollar cap |
| Banerjee & Veeravalli, *Data-Efficient Quickest Change Detection in Minimax Settings*, arXiv 1211.3729 (IEEE Trans. IT 2013) | DE-CuSum: skip observations while the statistic is low; constraint on the fraction of pre-change observations; asymptotically optimal as the false-alarm rate vanishes | Same: parametric, expected-fraction constraint, infinite horizon, no tariffs |
| Lau & Tay, *Asymptotically Optimal Sampling Policy for Quickest Change Detection with Observation-Switching Cost*, arXiv 1912.11693 | GLR CuSum with a sampling policy designed by quadratic programming; switching costs between actions | Switching cost rather than a spend cap; parametric |
| Gopalan, Lakshminarayanan & Saligrama, *Bandit Quickest Changepoint Detection*, NeurIPS 2021, arXiv 2107.10492 | Choose which stream components to observe; delay matches a lower bound | Chooses *where* to look, not *how much* to spend over time |
| Fellouris & Veeravalli, *Quickest Change Detection with Controlled Sensing*, IEEE JSAIT 2024, arXiv 2310.17223 | Chernoff-CuSum and Windowed Chernoff-CuSum: actions chosen to maximise estimated divergence | No budget; information-maximising action choice is exactly RAEA's growth step without the price |
| Naghshvar & Javidi, *Active Sequential Hypothesis Testing*, Ann. Statist. 41(6), 2013 | Chernoff-style action selection for testing | Fixed hypotheses, no resource constraint |
| Hou, Bidkhori & Banerjee, robust QCD with sampling control, arXiv 2412.20207 (metadata only) | Sampling control under model uncertainty | Metadata-level only; not used for claims |

**Synthesis.** Choosing observation intensity by expected information (Chernoff, WCC) and
sampling sparsely while evidence is low (DE-CuSum) are established. RAEA's growth step is a
discretised Chernoff rule and its evidence-triggered release is DE-CuSum-like. Neither can be
claimed. None of these works has a hard spend cap, a horizon-wide reserve, or a betting
statistic whose scale depends on the sampling rate.

## RQ2: anytime-valid methods with adaptive labelling

| Work | What it does | Where our setting differs |
|---|---|---|
| Waudby-Smith, Wu, Ramdas, Karampatziakis & Mineiro, *Anytime-valid off-policy inference for contextual bandits*, arXiv 2210.10768 (ACM/IMS JDS) | Importance-weighted confidence sequences valid at stopping times | Logging policy is given; no label budget |
| Xu, Karampatziakis & Mineiro, *Active, anytime-valid risk controlling prediction sets*, NeurIPS 2024, arXiv 2406.10490 | IPW betting e-process for risk control with predictable labelling policies, an expected label budget and a labelling floor; risk predictors reduce variance | Budget in expectation; floor `q_min` fixed; no tariffs; risk control rather than paired harm |
| Li et al., *Active Sequential Two-Sample Testing*, arXiv 2301.12616 | Hard label budget; retains the null when the budget runs out; anytime-valid p-value | Hard budget but no allocation over time against a late change |
| Zrnic & Candès, *Active Statistical Inference*, ICML 2024, arXiv 2403.03208 | Model-guided labelling for fixed-sample inference under an expected budget | Not sequential |
| Waudby-Smith & Ramdas, *Estimating means of bounded random variables by betting*, JRSSB 2024, arXiv 2010.09686 | Betting confidence sequences for bounded means | Engine only |
| Chugg, Cortes-Gomez, Wilder & Ramdas, *Auditing Fairness by Betting*, NeurIPS 2023, arXiv 2305.17570 | Sequential fairness audits by betting | No labelling cost |
| Podkopaev & Ramdas, *Tracking the risk of a deployed model and detecting harmful distribution shifts*, ICLR 2022, arXiv 2110.06177 | Sequential tests for a risk increase | Full labels |
| Timans, Verma, Nalisnick & Naesseth, *On Continuous Monitoring of Risk Violations under Unknown Shift*, UAI 2025, arXiv 2506.16416 | Betting tests for risk violations under unknown shift | Full labels; Paper 1 already uses it as an engine |

**Answer.** Among the retrieved works, only Li et al. has an almost-sure label cap, and it
stops when the budget is exhausted rather than allocating against a late change. Xu et al. is
the closest construction (predictable IPW betting with a budget) and must be cited as the
source of the validity argument. [unconfirmed: no retrieved work allocates a pathwise dollar
budget with time-varying tariffs for an anytime-valid test.]

## RQ3: online allocation under resource constraints

| Work | What it does | Where our setting differs |
|---|---|---|
| Badanidiyuru, Kleinberg & Slivkins, *Bandits with Knapsacks*, arXiv 1305.2545 (FOCS 2013, JACM 2018) | Bandits that stop when any resource runs out | Reward is observed; ours is evidence whose value depends on future harm |
| Liu, Jiang & Li, *Non-stationary Bandits with Knapsacks*, NeurIPS 2022, arXiv 2205.12427 | Primal-dual analysis; a global variation budget measure of non-stationarity | Closest regret framework for T3 |
| Balseiro, Lu & Mirrokni, *Dual Mirror Descent for Online Allocation Problems*, ICML 2020, arXiv 2002.10421; extended as *The Best of Many Worlds*, arXiv 2011.10124 (Operations Research) | Dual multiplier per resource updated by mirror descent; budget pacing in auctions | RAEA's dual price update is dual subgradient descent, a special case |
| Mahdavi, Jin & Yang, *Trading Regret for Efficiency: OCO with Long Term Constraints*, JMLR 13, 2012 | Constraints satisfied on average; trade-off of regret and violation | Ours forbids violation pathwise via a guard |

**Answer.** RAEA's price `lambda_t` is dual subgradient descent on a pacing constraint
(Balseiro-Lu-Mirrokni). It cannot be claimed. A reserve that releases by calendar time is a
pre-committed spending envelope; it is a design choice within that framework, not a new
algorithmic primitive.

## RQ4: rate-dependent support bound

Xu et al. impose a labelling floor so the IPW term stays bounded, and Waudby-Smith et al.
avoid a known bound on importance weights in their off-policy sequences. [unconfirmed: no
retrieved work analyses how the choice of `q` over time trades budget exhaustion against
inflation of a betting e-process's support bound.] The repository's own WP4 caveat (paced `q`
collapses during bursts) is the only documented instance found.

## Conclusion for WP2's decision rule

1. RAEA's components each reduce to known parts: the growth step to Chernoff/WCC information
   maximisation, the evidence release to DE-CuSum-style control, the price to dual pacing.
2. What remains unclaimed by retrieved work is the **setting**: a pathwise dollar cap with
   time-varying tariffs on a gated paired-harm e-process whose bound scales as `1/q`, and the
   resulting exhaustion-versus-inflation trade-off (RQ4).
3. The charter's narrowing applies: if RAEA wins, the contribution is "a reserve-and-price
   allocation that is valid, pathwise feasible and beats incumbents in this setting", with
   components credited to their sources. If it does not win, the setting and the trade-off
   measurement are a benchmark finding.

## References (verified)

See the tables; arXiv identifiers were checked on 2026-12-13.
