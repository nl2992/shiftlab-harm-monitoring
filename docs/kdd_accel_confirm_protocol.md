# Protocol 8 (frozen before any run): confirmation of the selected accelerated arm

Arm: `hpp_accel` = protocol-6 selection `acc_w300_t0.003_m4` (DELinearPaceAccel; h 0.03, b 0.002, on_boost 1.0, win 300, thr 0.003, mult 4). Comparators: `hpp` (h 0.03, b 0.002, on_boost 1.0) and `de` (h 0.05, b 0.002, on_boost 1.5). Horizon label rule of U02 in force. No parameter changes after this commit.

**Synthetic panel.** The protocol-4 cell set (240 cells), seeds 91,000,000 + 1000 * cell + rep, 100 replications on family A and 50 on family C (resources; half of protocol 4). Script `scripts/run_kdd_accel_confirm.py`.
**Real panel.** The 23 real tasks with the protocol-5 budget-scaled benign prefix, delays 0/25/100, budgets 5% and 10%, 40 natural and 20 sign-flipped null replications, seeds 91,500,000 + 1000 * task_index + rep, informative tasks (15) for detection, all tasks for budget. Script `scripts/run_kdd_accel_real.py`.

**Hypotheses (modest, non-inferiority style; effect sizes reported either way).**
- H-A1 later-episode detection, hpp_accel minus hpp, family A and C: lower bound > -0.03.
- H-A2 single-episode detection (harmful_burst), hpp_accel minus hpp: reported; the dev run showed a first-episode cost, so the same lower bound > -0.03 applies to first-episode detection in harm_recover_harm and to benign_then_harm detection.
- H-A3 benign-burst exhaustion at 10%, hpp_accel minus hpp: upper bound < +0.05.
- H-A4 false alarms: 0 pre-onset and 0 stable-null alarms per arm; budget violations exactly 0.
- H-A5 real informative tasks, hpp_accel minus hpp: natural-stream detection lower bound (task-cluster bootstrap) > -0.03; remaining budget at prefix end lower bound > -0.05; electricity UP detection reported separately.
- H-A6 hpp_accel minus de later-episode detection: lower bound > 0 (the paper's main claim is kept if hpp_accel replaces hpp).
Decision rule: the accelerated arm replaces hpp as the proposed method only if H-A1, H-A3, H-A4 and H-A5 hold; otherwise hpp stays and the accelerated arm is reported as a variant for short strong harm windows with its measured first-episode cost.
