# V1 reserve-aware gating: validation protocol (frozen before running)

Amendment A1 (dated 2026-12-19, from dev findings, before any validation run): primary harm level for all
subsequent selection and confirmation is `strong` (excess 0.3 = 3 eps); `moderate` stays as a secondary stress. Reason:
moderate harm at rho1=0.41 is undetectable even by full feedback on dev seeds (0.02). All arms use the SR started-mixture
engine (`@sr`) unless stated; the old mixture engine remains a labelled secondary.

V1: regular account (1-f) of budget paced like paced gating (rate floor 0.10); protected reserve f released (a) when fast
(50-event) disagreement cost >= kappa x slow (400-event) AND, if use_evidence, the e-process log-e >= lam, or (b) at
calendar fallback t >= 0.8 n. After release, rate = remaining / (min(400, n-t) x fast demand), clipped [0.10, 1]. Reserve
is never spent before release (pathwise); the hard cap is unchanged.
V1 grid (24): f in {0.2,0.3,0.5} x kappa in {2,3} x trigger in {burst-only, burst+evidence(lam=0.7)} x ... = 12; plus the
same 12 with fallback 1.0 (no calendar fallback) -> 24.
Tuned comparators (same validation seeds, comparable grid size): paced_gate@sr (no params), fixed_reserve@sr (f in {0.2,0.3,0.5} x release in {0.4,0.5,0.6,0.75}: 12), de_cusum_style@sr and @mix (h in {0.03,0.05,0.1} x b in {0.0005,0.001,0.002} x boost in {1.5,2,3} =27 each).

Validation seeds: grid stage 71000000 + 1000*cell + rep (60 reps); head-to-head stage 71500000 + 1000*cell + rep (200 reps) for
the selected config of each family. Cells: family A, B x scenarios {harmful_burst strong, benign_burst, stable_null} x r in {0.05, 0.10, 0.20}; rho1=0.41, onset 50%.
Selection score (fixed in advance): mean detection over harmful_burst cells - 0.5 x mean budget-exhaustion over benign_burst cells - 1.0 x max(0, mean false-alarm over null cells - 0.05). Ties -> fewer parameters / simpler.
Outputs: docs/kdd_v1_validation_results.md (+ csv). Negative results kept; no confirmatory seeds touched.
