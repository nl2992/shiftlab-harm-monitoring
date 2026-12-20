# T14/T16 protocol: real streams with an injected benign prefix. Frozen BEFORE any run: 2026-12-20

Aim: replicate the multi-episode mechanism (protocol 3) on the four real domains. Each real stream keeps its natural deterioration; a labelled benign-disagreement block is injected BEFORE it, so detection of the natural shift is the later episode. The injected part and the natural part are separated in every metric (alarm before the prefix end = false alarm in an injected null interval; alarm at or after it = natural detection).

## Construction
Streams, tasks, arms and parameters are exactly those of docs/kdd_realdelay_protocol.md (23 tasks: gas 1-6, UNSW x5, covertype x2, electricity x2, airlines x2, EIA x6; arms v2@sr, de_cusum@mix, de_cusum@sr, fixed_reserve@sr, paced_gate@sr; hard cap; drain=True). Informative tasks are the 15 whose full_feedback@sr alarms at delay 0 in docs/kdd_realdelay_results.md (membership fixed from that earlier run; the other 8 are controls).
Prefix (injected, zero excess, so the prefix is a null interval): events drawn from the stream's own validation segment for prices; disagreement rate 0.41 inside bursts (the synthetic benign burst rate) and the validation base rate between bursts; paired cost 0. Variants: single (one 600-event burst) and triple (3 x 200-event bursts separated by 2 x 200 base-rate events). The monitoring horizon becomes prefix + natural stream and the budget is the same fraction (5% or 10%) of mean price times the new horizon.
Budgets: 5% and 10% (the synthetic primary and stress levels, fixed before this run; not tuned on these streams). Imposed delays: 0, 25, 100 (constant). 50 coin-seed reps per task and variant, seeds 89,000,000 + 1000*task_index + rep. Null: sign-flipped natural costs with the same prefix, 20 reps/task/variant at delay 25.
The delays and the prefix are imposed (no domain records label-availability times or natural benign episodes); results are stated for imposed conditions.

## Hypotheses (modest, fixed now). Unit: informative tasks; 95% cluster bootstrap (resample tasks, then reps), 10,000 resamples, seed 1.
H-P1 (primary): natural-stream detection P(alarm at or after the prefix end), pooled over informative tasks, delays {25,100}, budgets {5%,10%}, both variants: v2@sr minus de_cusum@sr has a 95% CI lower bound > 0.
H-P2 (breadth): the same difference has a positive point estimate in at least 2 of the 4 domains (gas, covertype+electricity as c5b, eia; domain = the dataset key in the runner). Roadmap target (benefit in >= 2 domains) is reported as the count.
H-P3 (mechanism): remaining budget at the prefix end, v2@sr minus de_cusum@sr, CI lower bound > 0.
H-P4 (validity): budget violations exactly 0; false alarms inside the prefix (informative and control tasks, all arms) and alarms on sign-flipped nulls have Clopper-Pearson upper bound <= 5% per arm.
Descriptive: de_cusum@mix, fixed_reserve, paced_gate differences; delay 0; per-domain and per-variant; controls; prefix exhaustion rate.

## Decision
H-P1 and H-P3 hold: state the real-data downstream benefit under imposed conditions (the count of domains from H-P2 is reported). H-P1 does not hold: report the real-data result as measured and keep the claim on the synthetic panels. No gate is altered after the data are seen.
