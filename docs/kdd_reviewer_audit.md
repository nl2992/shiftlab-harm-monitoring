# T23: reviewer audit of papers/kdd2027/main.tex (2026-12-20)
Three passes over the manuscript: sequential statistics, data-mining / ML systems, applied monitoring. Each finding lists the action taken.

## Sequential statistics
- Validity statement vs. processing order. The abstract and Prop. 1 now separate event order (acquisition-time null, ND) from reveal order (adds LCI and propensity condition); the label-leak counterexample (4.3% vs 13.0% false alarms) sits next to the proposition. Done.
- Budget bound (Prop. 3) rests on bounded pacing pressure K and is uninformative for late onsets at small budgets. Stated in Sec. 4 and in the limitations. Done.
- Separation (Prop. 4) is an oracle-model statement with the same detector; the first-episode price (0.90 against 0.68) is stated beside it and measured in Sec. 6. Done.
- Multiplicity: every hypothesis was frozen before its run with a stated margin (0.03), and tables report the intervals for all of them, including those outside the margin (family C first-episode, real-stream non-inferiority). The family C first-episode interval reaching -3.7 points is now stated in Sec. 6.3. Done.
- Pooled real-data interval spans [-0.133, +0.135]; the paper reports it and the per-task breakdown rather than a significance claim. No action.

## Data mining / ML systems
- Novelty relative to budget pacing: the remaining-budget-over-remaining-time rate is standard in ad pacing (Agarwal et al., KDD 2014; verified citation added). The paper now says the rate is not claimed as new and names what is (setting, interaction with pausing, guarantees, later-episode evidence). Done.
- Baseline fairness: eight families, twelve configurations each, equal tuning on development seeds, selection rule fixed before held-out evaluation; the selection file is committed. Reported in Sec. 6.2. No action.
- Cost: the earlier V2 scalability numbers (Appendix) were measured; HPP's per-event cost was not measured separately and the paper makes no claim about it. No action.
- Reproducibility: protocols, seeds, scripts and raw archives are listed in the tracker; T24 re-derives the tables.

## Applied monitoring
- What a practitioner sets: the budget and the horizon; the pausing parameters are fixed across all experiments. Sentence added to Sec. 3. Done.
- Real data: delays and the benign prefix are imposed because no domain records label-availability times; stated in Sec. 7 and in the limitations. No action.
- Latency cost of preservation (36 / 66 events on harmful bursts) is in the abstract's companion text, Sec. 6.3 and the limitations. No action.
