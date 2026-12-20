# Protocol 7 (frozen before any monitor run): Criteo attribution streams with recorded conversion timing

Data: Criteo Attribution Modeling for Bidding (Diemert et al., AdKDD 2017), 16,468,027 impressions over 31 days (2,671,199 s), 675 campaigns, public on Hugging Face (`criteo/criteo-attribution-dataset`, CC BY-NC-SA 4.0). Impression timestamps and per-conversion timestamps are recorded: median conversion delay 3.7 days, 90th percentile 21 days. The file stays local (`data/criteo/`, not committed); `scripts/prep_criteo.py` and `scripts/build_criteo_streams.py` rebuild every derived table.

**Policies.** Reference R: logistic regression on 2^20 hashed categorical features (campaign, cat1..cat9), trained on impressions in days [0,5), label = attributed conversion within W = 1 day of the impression (y_W). Replacement variants D: (retrain) the same model trained on days [0,10); (stale) trained on days [0,2); (dropfeat) trained on days [0,5) without cat1..cat3. Each policy bids when its score is at or above the 70th percentile of its own scores on its training window. Decisions are frozen; no model sees the evaluation window.

**Streams.** Evaluation window days [10,31). One task per (campaign, variant) for the 40 campaigns with the most evaluation-window impressions, among those with at least 8,000; stream = the first min(n, 30,000) impressions of the campaign in time order; the first 200 events are the validation block. Disagreement A_t = bid_R != bid_D. Paired cost on disagreement: C_t = clip(5 (u_R - u_D) / 0.1, -5, 5) with u = bid (y_W cpo - cost), so harm means the replacement drops impressions that convert more often than about 2.3% (eps = 0.1 against c = 5); 0 on agreement. Unit label price.

**Delays (two stress readings, both in events via the stream's own timestamps).**
- *Fixed maturity* (inside the validity theory, non-informative): the label of event t is revealed when the clock passes timestamp_t + W, W = 1 day.
- *Actual timing* (outside the theory; informative): an attributed conversion within W is revealed at its conversion timestamp, every other label at timestamp_t + W. Reported as a stress test.

**Informative tasks.** Tasks where full feedback at zero delay alarms on the stream (as in protocol 5). Null streams: sign-flipped costs, 20 per task.

**Arms.** hpp, de_cusum, fixed_reserve and the protocol-6 selected accelerated arm, SR engine, hard cap, drain, budgets 5% and 10%, benign prefix of protocol 5 (length ceil(0.10 n / 0.41), disagreement 0.41, null law). Seeds 92,000,000 + 1000 * task_index + rep; 40 reps; 20 null reps.

**Hypotheses.** H-K1: remaining budget at prefix end, hpp minus de_cusum, cluster-bootstrap lower bound > 0. H-K2: natural-stream detection, hpp minus de_cusum, lower bound > -0.03 (non-inferiority, informative tasks). H-K3: zero hard-budget violations and zero prefix and null false alarms per arm. Effect sizes are reported either way. Leave-one-campaign-out and by-variant results are descriptive.

## Amendment 1 (2026-12-20, before any arm run)
The informative-task check (full feedback at zero delay, the only monitor run so far) found 0 of 120 tasks: the three planned replacements (retrain, stale, dropfeat) are benign against R on these campaigns (mean cost on disagreement 0.004 against eps 0.1). Two faulty-update variants are added to the variant set, keeping the rest of the protocol unchanged: (dropmost) trained on days [0,5) without campaign and cat1..cat6; (random) scores replaced by a fixed pseudo-random hash of the user id, as in a broken scoring service. The task set becomes 40 campaigns x 5 variants = 200. Informative tasks are chosen by the same full-feedback rule as before; the full-feedback count per variant is reported.

## Amendment 2 (2026-12-20, before any arm run)
At W = 1 day the five variants give mean paired cost on disagreement between -0.003 and 0.010 (eps 0.1): attributed conversions inside one day are too rare for any replacement, including the random scorer, to separate from R at c = 5 on 30,000-impression streams (0 of 200 tasks informative). The maturity window becomes W = 7 days (streams `streams_w7.parquet`, built with `CRITEO_W_DAYS=7 CRITEO_SUFFIX=_w7`); the 7-day maturity delay is about 1,000-8,000 events per task and is reported per task. At W = 7 the random scorer reaches mean cost 0.030 (max 0.147 across campaigns), so harm is resolvable on a subset of campaigns. Everything else in the protocol is unchanged; informative tasks again come from the zero-delay full-feedback rule.
