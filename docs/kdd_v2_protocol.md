# V2 two-timescale adaptive acquisition: validation protocol (frozen before running)

Motivation (dev + V1 validation): calendar reserve wins at r=20% but exhausts at low r; DE-CuSum pausing wins at r=5%; V1's
burst+evidence release under-spends. V2 combines horizon-preserving pacing, a slow/fast disagreement divergence signal, past-only
harm evidence (e-process log-e), and ON/OFF pausing.

V2 rule (all inputs past-only): slow demand d_s (400-event mean of disagreement x tariff), fast demand d_f (50-event). Burst B_t = [d_f >= kappa d_s].
Evidence E_t = [log-e_{t-1} >= lam]. Horizon-preserving pace q0 = remaining / ((n-t) max(d_f, d_s)). Multiplier m = up if B&E; down if B&~E; 1 otherwise.
ON/OFF state S as DE-CuSum-style (S -= scale*r_prev floor -h while ON; +b per OFF step); B&E forces ON. While ON: q = clip(m q0 / max(duty_400, 0.25), 0.02, 1); OFF: q=0 (stake 0, predictable). Engine: SR started mixture.
Grid (32): kappa {2,3} x up {1.5,2.5} x down {0.5,1.0} x lam {0,0.7} x (h,b) {(0.05,0.001),(0.05,0.002)}.
Seeds (validation block): grid 71600000+1000*cell+rep (60 reps); head-to-head 71800000+1000*cell+rep (200 reps) of V2-best vs tuned baselines
fixed_reserve@sr (f=0.5, rel=0.6), de_cusum@mix (h=.05,b=.001,boost=1.5), de_cusum@sr (h=.05,b=.002,boost=1.5), paced_gate@sr, V1-best. Same 18 cells as V1 protocol, strong harm.
Selection score identical to V1 protocol. Success to proceed to V3/freeze: V2 selection score exceeds the best tuned baseline's by a paired margin whose lower 95% bootstrap bound is > 0 in the head-to-head. Otherwise the candidate remains an ablation and the negative is recorded.
