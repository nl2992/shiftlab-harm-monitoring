# P0.2 audit: evidence bookkeeping under delays (2026-12-22)

Scope: `run_monitor` in `src/shiftlab/kdd/monitor.py`, the context value `ctx.last_r` consumed by `DECuSumStyle.observe`, `V2TwoTimescale.observe`, `DELinearPaceAccel.rate/observe`.

## Findings
1. **Stale `last_r` (defect, fixed).** `last_r` was assigned only when a factor was released. With random delays a tick can release 0 or several factors: on a 0-reveal tick the previous value was consumed again by the pausing statistic S and by the acceleration window (evidence counted twice); on a multi-reveal tick only the last factor was kept. The no-delay path had the same staleness whenever q = 0 while S >= 0 (protected-reserve and acceleration arms).
2. **Fix.** `ctx.last_r` is reset to 0 at the start of every tick and each factor processed that tick adds its normalised increment `v/b` once. Several simultaneous reveals therefore enter S as the sum of their increments (each once, in reveal order); a tick with no reveal contributes 0, so while no feedback arrives S neither rises nor falls from stale evidence (the +b recovery while OFF is unchanged). Fixed delay releases exactly one factor per tick after warm-up, so those results are unchanged.
3. **Scalar vs array zero delay.** After the fix, `delay=0` and `delays=zeros(n)` give identical rates and alarms for pace_only, DE-CuSum and accelerated hpp on the `mix` engine, and for pace_only on the SR engine (40 streams per case, 0 differences). **Remaining difference (by design, not changed):** on the SR engine with pausing policies (hpp, DE, accel) alarms differ in 4-6 of 40 streams. A paused step (q = 0) is skipped without an engine update on the scalar path, but the delayed path updates with a neutral factor (value 0, bound 1) to keep queue order, which advances the SR engine's internal index and so its start times. Both conventions are valid (the factor is neutral and predictable) but they are different tests. The scalar path is the one behind every existing headline result; switching it would change all SR numbers. Decision recorded as P0.2b.

## Effect of the `last_r` fix on existing mechanics (60 streams per cell, SR engine, benign_then_harm, n = 1500, budget 10%)
Alarm index changed (old vs new): hpp / DE with delay 0: 0, 0; fixed delay 25: 0, 0; accel: 1 (d0), 0 (d25). Random geometric delays (mean 40): hpp 8, DE 6, accel 8 of 60. So every fixed-delay and zero-delay result in the paper (hpp, DE, the corrected archives) is unchanged. Random-delay results (Protocol 12 / delay validity) and accelerated-arm runs with pauses must be re-run: tracked in P1.3 and P1.4.

## Tests
`test_last_r_counts_each_reveal_once_under_random_delays`, `test_scalar_zero_delay_equals_zero_delay_array` (4 cases). Suite: 271 pass.
