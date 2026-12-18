# UNSW-NB15: external-domain protocol

Frozen before any monitor is run on the streams. Seen beforehand: only the outcome-free facts in `unsw_facts.json` (event counts and disagreement counts per task and quarter) and the file structure
(`external_datasets_provenance.md`). The builder `scripts/build_unsw.py` also wrote the paired costs; nothing derived from them was read. The same analysis plan as `gas_sensor_protocol.md`.

## Data and order
All 2,540,047 flow records (the project page says 2,540,044; the files hold 3 more), sorted by `Stime` (stable). The capture is two sessions, 2015-01-22 and 2015-02-17/18, with a gap of about a month; order is by start time.
Labels are the dataset's `Label` and `attack_cat`; they are taken as ground truth.

## Tasks, policies, costs
Five one-versus-rest tasks, all reported: **any attack**, and attack category **Generic, Exploits, Fuzzers, DoS** (the four largest). Alarm if P(positive) >= 1/6; imposed costs: missed positive 5, false alarm 1.
- Features: 34 numeric columns (log1p of the absolute value, signed) plus one-hot of the eight most frequent `proto`, `state`, `service` values. IPs, ports, times and TCP base numbers are excluded.
- **Deployed:** standardised logistic regression (C = 1, 500 iterations) fit once on the first 200,000 flows.
- **Reference:** the same model refit at the start of each 100,000-flow block on the most recent 200,000 flows (labels assumed available at block start).
- Paired cost `Z = c(deployed) - c(reference)`, exactly zero when actions agree.
- **Stream:** every 100th flow from position 200,000 on: 23,401 events. Thinning is for computation; it keeps time order and the temporal structure at a coarser grain.
- **Outcome-free facts:** disagreements 72 / 137 / 255 / 146 / 171 (rates 0.31 / 0.59 / 1.09 / 0.62 / 0.73%) for any / Generic / Exploits / Fuzzers / DoS; none in the first quarter in any task. Disagreement is very rare.

## Monitors, runs, seeds
Frozen code, epsilon 0.1, alpha 0.05, tariff 1 per label, first 200 stream events as pacing warm-up (no labels, no evidence). Arms `gated_ht_paced` and uniform HT at fixed rate r; full feedback = uniform at r = 1. Budgets 0.05, 0.10, 0.20.
- **Alternative:** 100 query-coin replicates per task x budget x arm, seeds **70000000-70000099** (`default_rng([seed, 0])`, one coin vector shared across arms).
- **Null (random orientation):** 400 replicates per task, budgets 0.05 and 0.20, both arms, seeds **70100000-70100399**; coins `default_rng([seed, 0])`, signs `default_rng([seed, 1])` (independent streams; this fixes the seeding overlap found in the Gas Sensor null).
- Smoke test on separate seeds 70200000-70200003 before the registered run.

## Endpoints (as in the Gas Sensor protocol)
- **X1** upper 95% Clopper-Pearson bound on the false-alarm rate <= 0.05 in each of 5 x 2 x 2 = 20 null cells. (At 400 replicates 0 alarms gives an upper bound of 0.92%.)
- **X2** where full feedback alarms: gated alarm probability >= uniform alarm probability - 0.05 and gated median first-alarm event not later than uniform's, at each budget.
- **X3** where full feedback does not alarm: alarm probability <= 0.05 for both arms.
- Descriptive: alarm probability, median alarm event, labels spent, per task, budget and arm.

## Reading rules
- X1 fails: stop, investigate before reading X2 and X3.
- If full feedback alarms in no task, X2 is vacuous; report that and keep X1 and X3.
- Because disagreement is under 1.1%, gating will label at most a few hundred events; report that it is label-cheap and say plainly if it detects less than uniform. No retuning, no new tasks, no change of thinning.
- Claims limited to: the frozen logistic model's imposed-cost excess over a block-refit reference on real network flows.

## Limits stated in advance
One dataset from one lab capture with two sessions; tasks share data; costs imposed; thinning; reference is a retraining policy, not an oracle; logistic regression only; flows are not independent (attacks are bursts).
