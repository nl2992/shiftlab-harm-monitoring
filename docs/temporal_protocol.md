# Serial dependence, burst patterns and delayed feedback: protocol

Frozen before any run of the new generator on its test seeds. Extends `fair_comparison_protocol.md` (same arms, replay,
tariffs, epsilon 0.1, alpha 0.05, 3200 events, monitor start 800, validation 400-799, stakes (0.05,0.1,0.2,0.4,0.8),
held-out-stake growth endpoint with the stake fixed from a pilot block). Script: `scripts/run_temporal.py`.

## Generator
Per event: disagreement `A_t` from a two-state Markov chain with stationary rate `rho_t` and lag-1 autocorrelation `phi`:
`P(A_t=1 | A_{t-1}=1) = rho_t + phi (1 - rho_t)`, `P(A_t=1 | A_{t-1}=0) = rho_t (1 - phi)`, `phi` in {0, 0.5, 0.9}.
`D_t` and `y_t` as before given `A_t` (`D = 5` w.p. `p_t`, `-1` otherwise, on disagreements; `D = 0` on agreements;
`p = (1 + excess/rho)/6`). **Where the dependence sits:** on the disagreement process, which is what gating acts on.
Features and outcomes given `A_t` stay independent, so this does not test an autoregressive feature model; that
remains a limitation and is not claimed.

Patterns (harm starts at `onset`):
- **stable (localised harm):** `rho_t = rho`; `p` rises from the pre-onset value (excess 0.05) to the strong-harm value (excess 0.20).
- **burst (harmful adaptation):** `p` stays at its pre-onset value; `rho_t = 3 rho` from `onset` (excess `3 rho (6p-1) = 0.15`).
- **gradual:** as burst, with `rho_t` rising linearly from `rho` to `3 rho` over 800 events after `onset`, then held.

## Factorials and seeds (all new)
- **A, serial dependence (stable):** `phi` {0, 0.5, 0.9} x regime {sparse 0.05, low 0.09, medium 0.25} x budget {0.05, 0.10},
  onset 1600, 200 streams, seeds **67000000-67000199**.
- **B, patterns:** pattern {burst, gradual} x `phi` {0, 0.9} x regime {sparse, low} x budget {0.05, 0.10}, onset 1600,
  200 streams, seeds **67100000-67100199**. Burst at rho 0.25 or 0.40 would exceed 0.75, so those regimes are excluded.
- **C, onset timing:** sparse regime, stable, `phi` {0, 0.5, 0.9} x onset {1400, 2000, 2600} x budget {0.05, 0.10}, 200 streams,
  seeds **67300000-67300199** (onset 1600 comes from A).
- **Pilot, stake choice only (paths, no monitor):** 67200000-67200099, one pilot per (pattern, `phi`, regime).
- **Null calibration (boundary null, excess 0.10, no harm):** `phi` {0, 0.5, 0.9} x regime {sparse, medium} x budget 0.05,
  2000 streams per cell, seeds **67400000-67401999**, both arms.
- **Delay (post-processing, section below):** the A cells with `phi` 0.9, regimes sparse and low, budget 0.05, 200 streams.
Seeds from earlier series (58400000, 63xxxxxx, 64xxxxxx, 65xxxxxx, 66xxxxxx) are not reused.

## Delay model (EventOrderBuffer; no new replay)
Pacing and support bounds use disagreements and tariffs only, never labels, so propensities, spend and the e-process
increment sequence are the same as with immediate labels. Delay therefore only changes when each increment is released.
Each queried event `t` gets a label delay `d_t`; unqueried events resolve immediately; the buffer releases the contiguous
resolved prefix. Regimes: immediate (0), fixed 3, fixed 12, random uniform on {0,...,6}, bursty (90% delay 3, 10% delay 60).
Checks, all pre-stated: (1) the event index of the first alarm through the buffer equals the immediate-feedback alarm
index in every stream (exact equality); (2) wall-clock release of the alarm event `i` equals `max(i, max over queried j <= i of (j + d_j))`, so the wall-clock minus
event-index gap equals `max(0, max_j (j + d_j) - i)` and is never negative; (3) pending-label count and budget
exhaustion are reported. Event-time and wall-clock delays are both reported. No claim is made for delays that depend on the label
value or on the monitor's decisions.

## Endpoints and success (stated before running)
- **T1 calibration:** upper Clopper-Pearson 95% bound on the false-alarm rate at most 0.05 in each of the 12 null cells x 2 arms.
- **T2 growth predictor:** held-out-stake ratio within 20% of the exact predicted ratio in at least 80% of defined cells at
  budget 0.10 in factorial A, for each `phi` separately. Predictor from the pilot cost law, as in `heldout_stake_growth_protocol.md`.
- **T3 detection:** in A at the sparse regime, the paired detection difference (gated minus uniform) has a lower 95% bound
  above 0 at every `phi` and both budgets.
- **T4 dependence:** report the detection difference and growth ratio as a function of `phi`; no pass bar, descriptive.
- **T5 patterns (B):** detection difference and labels spent, per pattern, `phi`, regime, budget; the question is whether
  gating keeps its advantage when disagreement itself rises. Descriptive; strength of conclusion limited to what the cells show.
- **T6 onset (C):** detection probability against onset timing for both arms.
- **T7 delay:** checks (1) and (2) hold in 100% of streams; wall-clock delays reported.

## Reading rules
- T1 fails anywhere: stop and investigate the filtration and propensity assumptions before any power comparison.
- T3 fails at some `phi`: report the dependence level where the advantage disappears and narrow the operating claim.
- Under clustered disagreement the realised label rate can exceed budget in bursts; budget exhaustion is reported, not corrected.
- No correction term or retuning is fitted to these seeds.

## Amendment before any test-seed run (same day)
Check (2) originally read 'the largest delay among queried events up to and including the alarm event'. That is wrong: a
label requested long before the alarm has partly expired. The formula above is the correct statement of the buffer's
contiguous-prefix rule and was fixed before any test-seed run of `run_temporal.py`.
