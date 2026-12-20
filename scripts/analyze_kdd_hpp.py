"""Protocol 4 analysis (docs/kdd_protocol4.md). Usage: hpp.csv [out.txt]. Margin 0.03; paired percentile bootstrap, 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def boot(x, B=10000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x); m = np.array([x[rng.integers(0, n, n)].mean() for _ in range(B)]); return x.mean(), *np.percentile(m, [2.5, 97.5])
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
key = ["family", "scenario", "onset", "delay", "budget", "rep"]
def diff(sub, col, a, b): w = sub.pivot_table(index=key, columns="arm", values=col); return boot(w[a] - w[b])
f3 = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]; D3 = [25, 100, 200]; B2 = [.1, .2]
for fam in ("A", "C"):
    f = df[df.family == fam]
    if f.empty: continue
    P(f"\n## Family {fam}: rows {len(f)}, budget violations (capped arms) {int(f.viol.sum())}")
    late = f[f.scenario.isin(LATE) & f.delay.isin(D3) & f.budget.isin(B2)]
    t = diff(late, "detected", "hpp", "de"); P(f"H-S1 late detection hpp-de: {f3(t)}  lower>0: {t[1] > 0}  (+5pp target: {t[0] >= .05})")
    for s in LATE: P(f"   {s}: {f3(diff(late[late.scenario == s], 'detected', 'hpp', 'de'))}")
    for d in D3: P(f"   delay {d}: {f3(diff(late[late.delay == d], 'detected', 'hpp', 'de'))}")
    sing = f[(f.scenario == "harmful_burst") & f.delay.isin(D3) & f.budget.isin(B2)]; t = diff(sing, "detected", "hpp", "de"); P(f"H-S2 single-episode detection hpp-de: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    ben = f[(f.scenario == "benign_burst") & (f.budget == .1) & f.delay.isin(D3)]; t = diff(ben, "exhausted", "hpp", "de"); P(f"H-S3 benign exhaustion hpp-de (10%, d25-200): {f3(t)}  upper<+0.03: {t[2] < .03}")
    for d in D3: P(f"   delay {d}: {f3(diff(ben[ben.delay == d], 'exhausted', 'hpp', 'de'))}")
    h = f[(f.scenario == "harm_recover_harm") & f.delay.isin(D3)]
    if len(h): t = diff(h, "ep1", "hpp", "de"); P(f"H-S4 first-episode detection hpp-de: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
    t1 = diff(late, "detected", "hpp", "v2"); t2 = diff(ben, "exhausted", "hpp", "v2"); t3 = diff(late, "detected", "hpp", "de_tuned")
    P(f"H-S5 hpp-v2 late detection {f3(t1)} (lower>-0.03: {t1[1] > -0.03}); hpp-v2 benign exhaustion {f3(t2)} (upper<+0.03: {t2[2] < .03}); hpp-de_tuned late detection {f3(t3)} (lower>0: {t3[1] > 0})")
    nl = f[f.scenario.isin(LATE)]
    for a, g in nl.groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"H-S6 pre-onset false alarm {a}: {k}/{n} CP upper {cp(k, n):.4f}")
    for a, g in f[f.scenario == "stable_null"].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"H-S6 stable_null alarm {a}: {k}/{n} CP upper {cp(k, n):.4f}")
    P(f"desc remaining budget at onset hpp-de (late): {f3(diff(late, 'rem_at_onset', 'hpp', 'de'))}; mean detection time (censored lag, harmful_burst) hpp-de: {f3(diff(sing, 'lag', 'hpp', 'de'))}; late detection hpp-fixed_reserve: {f3(diff(late, 'detected', 'hpp', 'fixed_reserve'))}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_hpp_raw.txt", "w").write("\n".join(out) + "\n")
