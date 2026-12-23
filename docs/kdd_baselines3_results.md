# Protocol 11 amendment 4 results: feedback (PID) pacing comparator (P1.9)
Tuned on seeds 99.3M (60 reps/cell), picks committed (`kdd_baselines3_picks.json`) before the held-out run (99.6M, 12 cells x 300 reps, family A, SR engine, 10% budget). Raw: `kdd_baselines3_raw.txt`; 0 budget violations, 0 pre-onset alarms.
HPP reference (best J): later detection 0.453, benign exhaustion 0.058. Differences from HPP (95% paired bootstrap):
| arm | later detection | exhaustion |
|---|---|---|
| DE-CuSum | -0.136 [-0.158,-0.114] | +0.171 [+0.141,+0.202] |
| PID pacing, no pause | -0.045 [-0.063,-0.026] | +0.942 [+0.927,+0.958] |
| PID pacing + DE pause (kp 100, ki 0) | -0.019 [-0.039,+0.001] | +0.301 [+0.266,+0.336] |
| PID pacing + DE pause (kp 100, ki 1) | -0.015 [-0.034,+0.004] | +0.364 [+0.331,+0.399] |
Reading: a feedback pacer with the same evidence pause reaches HPP's detection level but exhausts the budget on benign bursts in 36-42% of paths against 5.8% for HPP; HPP's open-loop rate with horizon scaling by recent disagreement mass keeps the budget while PID control, which reacts to spend after it happens, does not. No tuned PID arm is better on both axes.
