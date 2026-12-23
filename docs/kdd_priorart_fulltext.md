# Full-text prior-art comparison for HPP (KDD)

Method: PDFs downloaded from arxiv.org and read via pdftotext (grep for budget/delay/pacing/pause/episode, then read the relevant sections). Not fetched in full: Agarwal et al. 2014 (no open PDF; only bibliographic record seen; no claims about its content beyond the title/abstract-level facts below).

Legend: HC = hard label cap; DL = delayed labels; ME = multi-episode / future-onset budget preservation; PH = pacing to a horizon; PB = pausing on benign evidence. Y / N / partial.

## Per-paper

### (a) Xu, Karampatziakis, Mineiro. Active, anytime-valid risk controlling prediction sets. arXiv 2406.10490 (NeurIPS 2024)
- Does: betting e-processes for anytime-valid risk control; a labeling policy q_t(X_t) flips a coin for each point; IPW-corrected wealth; optimal q and regret bound on wealth growth.
- Budget: B is a constraint on the expected labeling fraction (`E[q(X)] <= B`; normalising constants C_t keep it). Data i.i.d.; shift is listed as future work.
- HC N (expected); DL N; ME N; PH N (flat rate B); PB N.
- Closest overlap: active labeling with a budget inside a betting e-process, validity at all stopping times.
- Makes false/overclaimed: any sentence saying active, budgeted labeling inside anytime-valid betting is new. Our novelty is the hard cap, horizon pacing, delay and pausing, not budgeted betting.

### (b) Podkopaev & Ramdas. Tracking the risk of a deployed model and detecting harmful distribution shifts. arXiv 2110.06177 (ICLR 2022)
- Does: sequential tests (confidence sequences) that flag a significant increase of a risk over the source risk; separates harmful from benign shift.
- Labels: all test labels are assumed to be observed, "possibly in a delayed fashion" (intro and conclusion); delays/batches are mentioned but no label budget, no active selection.
- HC N; DL partial (mentioned as a setting; labeling is not acquisition-limited); ME N; PH N; PB partial (ignores benign shift in the test sense, no acquisition pausing).
- Closest overlap: delayed labels plus anytime-valid monitoring of a deployed model.
- Makes false: "first anytime-valid monitor that tolerates delayed labels". Our delay claim must be "validity in event order when label purchase decisions depend on the data, with labels bought only on disagreements".

### (c) arXiv 2605.28533, Tenzer, Tolochinsky, Romano. Semi-Supervised Hypothesis Testing by Betting on Predictions
- Note: the task description ("testing by betting under label/concept shift") matches; it is a semi-supervised sequential test, not a monitoring-with-budget paper.
- Does: e-statistic from labeled batches plus unlabeled X; model fit on labeled data imputes labels for unlabeled X; valid under label shift or concept shift nulls; e-process over steps (n labeled samples per step, N unlabeled).
- Labels are given in fixed per-step batches; there is no choice of which labels to buy, no budget accounting, no delay.
- HC N; DL N; ME N; PH N; PB N.
- Closest overlap: anytime-valid betting e-process that uses predictions to save labels.
- Makes false: nothing in our claims. Cite as e-process from unlabeled data (an alternative route to label saving).

### (d) Zrnic & Candes. Active Statistical Inference. arXiv 2403.03208 (ICML 2024; v3 2026)
- Does: sampling rule pi(x) from model uncertainty, IPW prediction-powered estimator, CLT intervals; batch and sequential variants.
- Budget: n_b bounds E[n_lab]; text says it can be met with high probability. **Sequential pacing rule (Eq. 8):** imaginary budget n_b,t = t n_b / n, remaining budget n_Delta,t = n_b,t - n_lab,t-1, `pi_t(x) = clip(eta_t u_t(x), n_Delta,t)` plus occasional forced spend so the budget is used up. This is horizon pacing.
- HC partial (expected, w.h.p. remark); DL N; ME N; PH Y (spread budget over n observations); PB N (no pause; asymptotic CIs, not anytime-valid).
- Closest overlap: pacing label spend over a known horizon via remaining budget.
- Makes false/overclaimed: "pacing of label purchases to a horizon is new". Safe: our pacing uses the remaining budget over the remaining horizon times recent *demand* m_t (disagreement rate), is a hard cap, and the pacing is coupled to the e-process and the pause rule, with a bound on the budget left at a future onset.

### (e) Kilian, Cortinovis, Caron. Anytime-valid, Bayes-assisted, Prediction-Powered Inference. arXiv 2505.18000
- Does: asymptotic confidence sequences for PPI with a large initial unlabeled pool and a labeled stream; Bayes-assisted prior on prediction quality.
- States that Csillag et al.'s method needs an active-learning setup where every observation is labeled with positive probability.
- HC N; DL N; ME N; PH N; PB N.
- Closest overlap: anytime-valid label-saving inference. No real overlap with our claims. Citation only.

### (f) Csillag, Struchiner, Goedert. Prediction-Powered E-Values. arXiv 2502.04294 (ICML 2025)
- Does: any e-value procedure has a prediction-powered counterpart; sequential/anytime-valid; includes an active variant with labelling probability tuned to a labelling budget pi_inf (e.g., 0.5-10% of points) and a change-point detection experiment.
- Budget is a rate (probability), fixed in advance.
- HC N (rate); DL N; ME N; PH N; PB N.
- Closest overlap: label-budgeted active e-values applied to change-point detection.
- Makes false: "label-budgeted e-value change detection is new". Keep the claim to hard cap + pacing + delay.

### (g1) Banerjee & Veeravalli. Data-Efficient Quickest Change Detection in Minimax Settings. arXiv 1211.3729 (IEEE Trans. IT 2013)
- Does: DE-CuSum, on-off observation control: sampling stops while the CuSum statistic is below a threshold; asymptotically optimal delay subject to the fraction of observations taken before the change; beats fractional (coin-toss) sampling.
- HC N (average fraction before change); DL N; ME N (single change); PH N; PB Y (that is exactly the pause idea).
- Closest overlap: pausing observation (here, labels) when evidence indicates no change. Our statistic is "DE-CuSum-style", so say so and cite precisely.
- Makes false: any phrasing that the pause mechanism is new. New: using it to preserve a hard budget for later episodes with e-process validity.

### (g2) DISCERN: Balachandran. Pay Only for Disagreement: Certified No-Regression Verdicts for Model Updates with Matching Label-Complexity Bounds. arXiv 2609.17560 (v2, Dec 2026)
- Identified as the DISCERN paper (the abstract names the method DISCERN). Not DE-CuSum related.
- Does: sequential audit of an incumbent vs. a candidate; labels bought only where they disagree (rate rho); anytime-valid confidence sequence on the paired risk difference; returns SAFE / REGRESSION; label count Theta(rho^2/eps^2); 109 real LLM updates, 845 audits, one false verdict.
- Streams are i.i.d. (limitations: replay, i.i.d.); labels bought for every disagreement (no cap); no label delays found in text; sequence-level soundness over successive updates splits the *error* budget (delta^(k) ~ k^-2) across audits, not the label budget; drift handled only as a plain interval.
- HC N; DL N; ME partial (error budget across audits, not label capacity); PH N; PB N.
- **Closest overlap to our whole paper**: disagreement-only label purchase + anytime-valid verdict for a deployed/candidate pair. Must be cited and positioned as the zero-cap, no-delay, single-episode baseline. Our greedy acquisition baseline is effectively DISCERN-style acquisition.
- Makes false: any sentence claiming that disagreement-only labeling for anytime-valid model-update monitoring is new. Also claims of "first anytime-valid regression monitor under label cost".

### (h) Agarwal, Ghosh, Wei, You. Budget Pacing for Targeted Online Advertisements at LinkedIn. KDD 2014 (DOI 10.1145/2623330.2623366)
- Full text could not be fetched (no arXiv; only bibliographic record). From the record only: adds a pacing layer to GSP ad ranking that uses supply patterns to spend limited budget. Cannot assess HC/DL/ME/PH/PB beyond that. Cite as the origin of the pacing analogy only, without claims about its content.

### (i) Related budgeted active evaluation
- **Angelopoulos, Eisenstein, Berant, Agarwal, Fisch. Cost-Optimal Active AI Model Evaluation. arXiv 2506.07949.** Sequential sampling of an expensive rater given a total budget B under the Zrnic-Candes estimator; stops when cost reaches B. HC Y (stop at B) ; DL N; ME N; PH N (static optimal policy); PB N. Not anytime-valid.
- **Zhou, Xie, Liu. Optimal Labelling Designs for Sequential Decisions on Language Model Updates (SOLD). arXiv 2611.29416.** Testing-by-betting; labels one prompt at a time, judge-guided design via PPI, stops once conclusive; mentions that a fixed budget may waste labels or run out. HC N (stopping rule, no cap management); DL N; ME N; PH N; PB N. Closest on "label design inside betting e-process for model updates".
- **Pyeon, Cacciarelli, Paynabar. Adaptive Sampling Framework for Detecting Localized Concept Drift under Label Scarcity. arXiv 2511.02452.** Per-step label budget M, residual-based exploration/exploitation, EWMA monitoring for regression drift; intro notes labels are expensive or delayed but the method does not model delay; no anytime validity. HC partial (per-step M); DL N; ME N; PH N (flat per step); PB N.

## Summary matrix

| Paper | HC | DL | ME | PH | PB | anytime-valid |
|---|---|---|---|---|---|---|
| Xu et al. 2406.10490 | N (expected) | N | N | N | N | Y |
| Podkopaev-Ramdas 2110.06177 | N | partial | N | N | partial | Y |
| Tenzer et al. 2605.28533 | N | N | N | N | N | Y |
| Zrnic-Candes 2403.03208 | partial | N | N | **Y** | N | N (CLT) |
| Kilian et al. 2505.18000 | N | N | N | N | N | asymptotic |
| Csillag et al. 2502.04294 | N (rate) | N | N | N | N | Y |
| DE-CuSum 1211.3729 | N | N | N | N | **Y** | n/a |
| DISCERN 2609.17560 | N | N | partial (error alpha only) | N | N | Y |
| Agarwal 2014 | not read | | | | | |
| Angelopoulos 2506.07949 | Y (stop at B) | N | N | N | N | N |
| SOLD 2611.29416 | N | N | N | N | N | Y |
| Pyeon 2511.02452 | partial | N | N | N | N | N |

No paper read handles ME (budget preserved for a future onset) or the combination of a hard cap with delay in event order. PH exists in Zrnic-Candes (spreading rule), PB in DE-CuSum, disagreement-only labeling in DISCERN.

## Ranked edits to related-work / novelty wording (positive, precise)

1. **Disagreement-only labeling (DISCERN).** Replace any "we label only on disagreements" novelty framing with:
   "Disagreement-only labeling is the efficient core of certified model-update audits (DISCERN; Balachandran 2026): both models incur the same loss where they agree, so the risk difference lives on the disagreement fraction. We take this acquisition rule as given and ask what happens when the label supply is a hard, finite resource that must last across a stream of episodes."
2. **Pacing (Zrnic and Candes).** Replace any "pacing is new" with:
   "Active inference spreads a label budget over a known horizon through the remaining-budget rule of Zrnic and Candes (2024). HPP applies remaining-budget pacing to a sequential regression monitor with a hard cap, scales it by recent disagreement demand, and couples it to an anytime-valid e-process and a pause rule."
3. **Pausing (DE-CuSum).** Replace "pausing" novelty with:
   "Our pause rule follows the on-off observation control of DE-CuSum (Banerjee and Veeravalli, 2013), which stops sampling while the detection statistic indicates no change. We use it to protect label capacity for later episodes, and prove that the budget left at a future onset is bounded below independently of the label delay."
4. **Active budgeted anytime-valid inference.** Replace broad "budgeted anytime-valid" statements with:
   "Anytime-valid inference with active labeling was developed for risk control (Xu et al., 2024) and for prediction-powered e-values and change detection (Csillag et al., 2025), with a budget imposed as an expected labeling rate. We impose a hard cap on total spend, let labels arrive late, and report validity in event order."
5. **Delayed labels (Podkopaev and Ramdas).** Replace any "first to handle delay" with:
   "Tracking a deployed model under delayed labels is the setting of Podkopaev and Ramdas (2022), where every label is eventually observed. In our setting labels are bought, so the purchase decision itself depends on past data and delayed outcomes; Theorem 1 gives validity in event order for that case."
6. **Second-episode claim (contribution 5).** Replace with:
   "Greedy acquisition, as used by disagreement-only audits, can spend its entire cap on a benign burst, after which a later regression is tested at power at most alpha. Pacing with pausing keeps a guaranteed fraction of the cap available for the next onset."
   (State the theorem conditions in the next sentence; no extra hedge.)

## Citations to add (all opened)

- Xu, Karampatziakis, Mineiro. Active, anytime-valid risk controlling prediction sets. NeurIPS 2024. arXiv:2406.10490.
- Podkopaev, Ramdas. Tracking the risk of a deployed model and detecting harmful distribution shifts. ICLR 2022. arXiv:2110.06177.
- Zrnic, Candes. Active Statistical Inference. ICML 2024. arXiv:2403.03208.
- Csillag, Struchiner, Goedert. Prediction-Powered E-Values. ICML 2025. arXiv:2502.04294.
- Kilian, Cortinovis, Caron. Anytime-valid, Bayes-assisted, Prediction-Powered Inference. arXiv:2505.18000 (2025).
- Tenzer, Tolochinsky, Romano. Semi-Supervised Hypothesis Testing by Betting on Predictions. arXiv:2605.28533 (2026).
- Banerjee, Veeravalli. Data-Efficient Quickest Change Detection in Minimax Settings. IEEE Trans. Inf. Theory 2013. arXiv:1211.3729 (arXiv v1 dated Nov 2012; check the journal year before citing).
- Balachandran. Pay Only for Disagreement: Certified No-Regression Verdicts for Model Updates with Matching Label-Complexity Bounds (DISCERN). arXiv:2609.17560 (2026). **Must cite.**
- Zhou, Xie, Liu. Optimal Labelling Designs for Sequential Decisions on Language Model Updates (SOLD). arXiv:2611.29416 (2026).
- Angelopoulos, Eisenstein, Berant, Agarwal, Fisch. Cost-Optimal Active AI Model Evaluation. arXiv:2506.07949 (2025).
- Pyeon, Cacciarelli, Paynabar. An Adaptive Sampling Framework for Detecting Localized Concept Drift under Label Scarcity. arXiv:2511.02452 (2025).
- Agarwal, Ghosh, Wei, You. Budget Pacing for Targeted Online Advertisements at LinkedIn. KDD 2014. DOI 10.1145/2623330.2623366. (Bibliographic record only; full text not read. Cite for the pacing analogy only.)

## Caveats on this review
- Agarwal et al. 2014 was not read in full.
- DISCERN's i.i.d./no-delay/no-cap statements come from keyword searches of the text (limitations section, assumptions, Prop. 12 on sequences of audits); a quick manual pass over its appendix on drift (Prop. 14) is worthwhile before submission.
- DISCERN and SOLD are Dec 2026 arXiv versions; reviewers may treat them as concurrent. Cite either way, framed as complementary.
