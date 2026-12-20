"""Protocol 8 synthetic analysis (docs/kdd_accel_confirm_protocol.md). Usage: accel_confirm_synth.csv [out.txt]. Paired percentile bootstrap, 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def boot(x, B=10000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(B)]); return x.mean(), *np.percentile(m, [2.5, 97.5])
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
key = ["family", "scenario", "onset", "delay", "budget", "rep"]
def diff(sub, col, a, b): w = sub.pivot_table(index=key, columns="arm", values=col); return boot(w[a] - w[b])
f3 = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]; D3 = [25, 100, 200]; B2 = [.1, .2]
P(f"rows {len(df)}, alarms at or after the horizon {int((df.alarm >= 2400).sum())}, budget violations {int(df.viol.sum())}")
for fam in ("A", "C"):
    f = df[df.family == fam]; P(f"\n## Family {fam}: rows {len(f)}")
    late = f[f.scenario.isin(LATE) & f.delay.isin(D3) & f.budget.isin(B2)]
    t = diff(late, "detected", "hpp_accel", "hpp"); P(f"H-A1 late detection accel-hpp: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    for s in LATE: P(f"   {s}: {f3(diff(late[late.scenario == s], 'detected', 'hpp_accel', 'hpp'))}")
    sing = f[(f.scenario == "harmful_burst") & f.delay.isin(D3) & f.budget.isin(B2)]; t = diff(sing, "detected", "hpp_accel", "hpp"); P(f"H-A2 single-episode detection accel-hpp: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    bt = late[late.scenario == "benign_then_harm"]; t = diff(bt, "detected", "hpp_accel", "hpp"); P(f"H-A2 benign_then_harm accel-hpp: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    h = f[(f.scenario == "harm_recover_harm") & f.delay.isin(D3)]
    if len(h): t = diff(h, "ep1", "hpp_accel", "hpp"); P(f"H-A2 first-episode (harm_recover_harm) accel-hpp: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    ben = f[(f.scenario == "benign_burst") & (f.budget == .1) & f.delay.isin(D3)]; t = diff(ben, "exhausted", "hpp_accel", "hpp"); P(f"H-A3 benign exhaustion accel-hpp (10%): {f3(t)}  upper<+0.05: {t[2] < .05}")
    for a, g in f[f.scenario.isin(LATE)].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"H-A4 pre-onset false alarm {a}: {k}/{n} CP upper {cp(k, n):.4f}")
    for a, g in f[f.scenario == "stable_null"].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"H-A4 stable_null alarm {a}: {k}/{n} CP upper {cp(k, n):.4f}")
    t = diff(late, "detected", "hpp_accel", "de"); P(f"H-A6 late detection accel-de: {f3(t)}  lower>0: {t[1] > 0}")
    t = diff(late, "detected", "hpp", "de"); P(f"   (hpp-de late detection for reference: {f3(t)})")
    t = diff(late, "rem_at_onset", "hpp_accel", "hpp"); P(f"   remaining budget at onset accel-hpp: {f3(t)}")
    t = diff(sing, "detected", "hpp_accel", "de"); P(f"   single-episode accel-de: {f3(t)}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_accel_confirm_raw.txt", "w").write("\n".join(out) + "\n")
