"""T06: latency and cumulative-loss analysis of V2 vs DE-CuSum from the Phase 2 confirmatory archive (seeds 83,000,000; panel frozen before the run).
lag is censored at the horizon (n - onset when undetected), so mean(lag) is the restricted mean detection time (RMST) over the post-onset horizon."""
import numpy as np, pandas as pd
d = pd.read_csv("artifacts/kdd_raw/ablate_confirm.csv.gz"); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def boot(x, B=10000):
    x = np.asarray(x, float); i = rng.integers(0, len(x), (B, len(x))); m = x[i].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
H = d[(d.scenario == "harmful_burst") & (d.harm == "strong") & d.delay.isin([25, 100, 200]) & d.budget.isin([.1, .2])]
key = ["scenario", "harm", "onset", "delay", "budget", "rep"]
w = lambda col, sub=H: sub.pivot_table(index=key, columns="arm", values=col)
P(f"## T06 latency (harmful_burst, strong, delays 25/100/200, budgets 10/20 pct, pooled over onsets; n paired paths = {len(w('lag'))})")
lag = w("lag"); m, lo, hi = boot(lag.v2 - lag.de); P(f"RMST (censored mean lag, events) de {lag.de.mean():.0f}, v2 {lag.v2.mean():.0f}; V2-de {m:+.1f} [{lo:+.1f},{hi:+.1f}]")
P(f"median censored lag: de {H[H.arm=='de'].lag.median():.0f}, v2 {H[H.arm=='v2'].lag.median():.0f} ({H[H.arm=='v2'].lag.median()/H[H.arm=='de'].lag.median()-1:+.1%})")
for D in (150, 300, 600, 1200):
    h = H.assign(by=((H.detected == 1) & (H.lag <= D)).astype(int)); x = w("by", h); m, lo, hi = boot(x.v2 - x.de)
    P(f"detected within {D:4d} events: de {x.de.mean():.3f} v2 {x.v2.mean():.3f}  V2-de {m:+.4f} [{lo:+.4f},{hi:+.4f}]")
P("Cumulative undetected harm exposure = censored lag here (harm persists from onset), so RMST is also the exposure measure; lower is better.")
P("\nBy delay (RMST V2-de, detection V2-de):")
for dl in (25, 100, 200):
    s = H[H.delay == dl]; a = w("lag", s); b = w("detected", s); m, lo, hi = boot(a.v2 - a.de); m2, lo2, hi2 = boot(b.v2 - b.de)
    P(f"  delay {dl:3d}: RMST {m:+.1f} [{lo:+.1f},{hi:+.1f}]   detection {m2:+.4f} [{lo2:+.4f},{hi2:+.4f}]")
P("\nFalse alarms (stable_null, all cells): " + ", ".join(f"{a} {int(g.false_alarm.sum())}/{len(g)}" for a, g in d[d.scenario == 'stable_null'].groupby('arm') if a in ('de', 'v2')) + "  -> detection compared at equal (zero observed) false-alarm control")
open("docs/kdd_latency_raw.txt", "w").write("\n".join(out) + "\n")
