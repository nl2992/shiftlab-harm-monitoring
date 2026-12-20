# T06: detection latency and cumulative exposure (tracker 3, 2026-12-20)
Source: Phase 2 confirmatory archive (seeds 83,000,000, panel frozen before the run; docs/kdd_delay2_results.md). Script: scripts/analyze_kdd_latency.py. Raw output below. No new simulation.

## Result (negative for V2 on timeliness)
V2 and DE-CuSum have the same detection by the end of the horizon (-0.004) but V2 detects LATER:
- restricted mean detection time (censored mean lag): V2 966 vs DE-CuSum 899 events, V2 - de = +66.9 [+60.6, +73.5] (about +7%); the median censored lag is +20.8% (860 vs 712).
- detection within a deadline: within 600 events V2 - de = -0.047 [-0.052, -0.041]; within 1,200 events -0.064 [-0.073, -0.056]. Within 150 or 300 events both are near zero (almost no detection that early).
- cumulative undetected harm exposure equals the censored lag in this scenario (harm persists from onset), so V2 has about 7% more exposure.
- by delay, the latency penalty is +80, +65, +55 events at delays 25, 100, 200; end-of-horizon detection differences are +0.009, -0.007 and -0.015 [-0.027, -0.002].
- false alarms: 0/4800 for both arms on stable_null, so the comparison is at equal (observed zero) false-alarm control.

## Consequences
- No claim of strict Pareto dominance. V2 buys lower benign-burst exhaustion (25.3% -> 10.4% pooled; see docs/kdd_delay2_results.md) at the price of slower detection of a harmful burst in the single-episode setting.
- The earlier reading "matches DE-CuSum on detection" holds only for end-of-horizon detection and must be stated with this timeliness cost. The paper's abstract and Table must carry both.
- The resource benefit is worthwhile only if preserved budget converts into detection of a LATER regression; that is the T07-T10 question (protocol 3). Until H-M1 is tested, the honest framing is a trade-off.

## Raw output
```
## T06 latency (harmful_burst, strong, delays 25/100/200, budgets 10/20 pct, pooled over onsets; n paired paths = 7200)
RMST (censored mean lag, events) de 899, v2 966; V2-de +66.9 [+60.6,+73.5]
median censored lag: de 712, v2 860 (+20.8%)
detected within  150 events: de 0.000 v2 0.000  V2-de -0.0001 [-0.0004,+0.0000]
detected within  300 events: de 0.009 v2 0.009  V2-de +0.0001 [-0.0017,+0.0019]
detected within  600 events: de 0.160 v2 0.113  V2-de -0.0465 [-0.0524,-0.0406]
detected within 1200 events: de 0.424 v2 0.360  V2-de -0.0642 [-0.0726,-0.0560]
Cumulative undetected harm exposure = censored lag here (harm persists from onset), so RMST is also the exposure measure; lower is better.

By delay (RMST V2-de, detection V2-de):
  delay  25: RMST +80.4 [+67.4,+93.8]   detection +0.0088 [-0.0071,+0.0246]
  delay 100: RMST +65.3 [+55.1,+76.2]   detection -0.0071 [-0.0208,+0.0067]
  delay 200: RMST +55.0 [+46.0,+63.9]   detection -0.0146 [-0.0271,-0.0021]

False alarms (stable_null, all cells): de 0/4800, v2 0/4800  -> detection compared at equal (zero observed) false-alarm control
```
