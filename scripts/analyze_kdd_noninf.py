"""Analysis for docs/kdd_noninf_protocol.md. Usage: noninf.csv"""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
def paired(sub, col):
    w = sub.pivot_table(index=["scenario","harm","onset","delay","budget","rep"], columns="arm", values=col)
    return w
def boot(d, B=10000):
    d = d.dropna().values; n = len(d); m = d.mean()
    bs = np.array([d[rng.integers(0, n, n)].mean() for _ in range(B)]); return m, *np.percentile(bs, [2.5, 97.5])
def cp_upper(k, n): return 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
out = []
def P(s): print(s); out.append(s)
for fam in ("A", "C"):
    f = df[df.family == fam]; P(f"\n## Panel {fam}  (rows {len(f)}, budget violations {int(f.viol.sum())})")
    h = f[(f.scenario == "harmful_burst") & f.budget.isin([.1, .2])]
    for name, ds in (("H-N1 delays 25/100/200", [25,100,200]), ("H-N2 delay 0", [0])):
        w = paired(h[h.delay.isin(ds)], "detected"); m, lo, hi = boot(w["v2"] - w["de"])
        P(f"{name}: V2-de detection {m:+.4f} [{lo:+.4f},{hi:+.4f}]  non-inferior at -0.03: {lo > -0.03}")
    for d in (0, 25, 100, 200):
        w = paired(h[h.delay == d], "detected"); m, lo, hi = boot(w["v2"] - w["de"]); P(f"   delay {d}: {m:+.4f} [{lo:+.4f},{hi:+.4f}]")
    b = f[(f.scenario == "benign_burst") & (f.budget == .1) & f.delay.isin([25,100,200])]
    w = paired(b, "exhausted"); m, lo, hi = boot(w["v2"] - w["de"])
    P(f"H-N3 benign exhaustion 10% budget, delays 25-200: V2-de {m:+.4f} [{lo:+.4f},{hi:+.4f}]  no worse (<+0.03): {hi < 0.03}")
    for d in (25, 100, 200):
        w = paired(b[b.delay == d], "exhausted"); m, lo, hi = boot(w["v2"] - w["de"]); P(f"   delay {d}: {m:+.4f} [{lo:+.4f},{hi:+.4f}]")
    s = f[f.scenario == "stable_null"]
    for a, g in s.groupby("arm"): P(f"stable_null false alarm {a}: {int(g.false_alarm.sum())}/{len(g)} CP upper {cp_upper(int(g.false_alarm.sum()), len(g)):.4f}")
    w = paired(h[h.delay.isin([25,100,200])], "detected")
    for a in ("v2_nopause", "de_pa"): m, lo, hi = boot(w["v2"] - w[a]); P(f"descriptive V2-{a} detection {m:+.4f} [{lo:+.4f},{hi:+.4f}]")
open("docs/kdd_noninf_results_raw.txt", "w").write("\n".join(out))
