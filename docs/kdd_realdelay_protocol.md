# Phase 5 protocol: imposed label-delay replay on the frozen real streams. Frozen BEFORE any run: 2026-12-19
IMPORTANT: the delays below are IMPOSED replay delays (a label bought at event t is revealed d events later). They are not historical label-release times; none of the four domains records outcome-availability times. A domain with genuine recorded release times was not available (stated as a limitation, not a result).
Streams: exactly the frozen constructions of C5 (Gas Sensor tasks 1-6, UNSW tasks any/DoS/Exploits/Fuzzers/Generic), C5b (Electricity UP/DOWN, Covertype CLS1/CLS2, Airlines DELAY/ONTIME) and C4b (EIA forecast pair: US48, PJM, MIDA, MIDW, MISO, TEX); all tasks of every parquet are run, none dropped. Airlines and UNSW are retained as controls (previously vacuous).
Arms (all capped, drain=True, reps = coin seeds 85,000,000 + 1000*task_index + rep, 50 reps/cell): de_cusum@mix, de_cusum@sr (engine-matched), v2@sr, fixed_reserve@sr, paced_gate@sr, with the same parameters as the synthetic panel (docs/kdd_delay2_protocol.md). Reference: full_feedback@sr (drain, rep 0) at each delay.
Grid: delay {0, 25, 100} (imposed, constant), budget {5, 10, 20%}. Null: sign-flipped costs, 20 reps/task at delay 25, budgets 5/10/20%.
Informative task = full_feedback@sr alarms at delay 0 (rule fixed now; the run decides membership, not outcomes of capped arms).
Metrics per task x arm x delay x budget: alarm probability, median first alarm among alarmed runs, spend, exhaustion, pending at stop; budget violations must be 0.
Registered hypotheses (modest): 
 H-R1 (mechanism direction): for each informative domain d (mean over its informative tasks, budgets 10 and 20%), the change in alarm probability from delay 0 to delay 100 is smaller (more negative) for de_cusum@mix than for v2@sr and than for de_cusum@sr. Success: holds for the mix comparison in >= 2 informative domains (target relaxed from 3 by the tracker); the engine-matched comparison is reported, no success threshold (the synthetic confirmation found none).
 H-R2: benign-like exhaustion is not measurable on real data; report exhaustion rate by arm descriptively.
 H-R3 (validity): sign-flipped nulls: simultaneous CP upper bound <= 5% per arm; violations 0.
Decision: if H-R1 holds in <2 domains, record that the synthetic delay-fragility of mix-engine pausing is not reproduced on real streams.
