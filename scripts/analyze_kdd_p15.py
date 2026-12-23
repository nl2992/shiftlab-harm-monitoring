"""Protocol 15 analysis (docs/kdd_realworld_protocol.md). Usage: p15_prefix.csv p15_chron.csv out.txt. Two-stage cluster bootstrap (families, then tasks within family), 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
pre = pd.read_csv(sys.argv[1]); chr_ = pd.read_csv(sys.argv[2]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
for d in (pre, chr_): d["task"] = d.task.astype(str)
ff = chr_[(chr_.arm == "full_feedback@sr") & (chr_.delay == 0) & (chr_.alarm >= 0)]; inf = set(zip(ff.ds, ff.task))
fam = pre.drop_duplicates(["ds", "task"]).set_index(["ds", "task"]).family.to_dict()
P(f"tasks {len(fam)}; informative {len(inf)}; informative per family: " + ", ".join(f"{f} {sum(1 for k in inf if fam[k]==f)}/{sum(1 for k,v in fam.items() if v==f)}" for f in sorted(set(fam.values()))))
P(f"prefix rows {len(pre)}, chronological rows {len(chr_)}; budget violations {int(pre.viol.sum())} / {int(chr_.viol.sum())}")
def per_task(df, col, a, b, delays):
    d = df[(df["null"] == 0) & df.delay.isin(delays) & df.arm.isin([a, b])]
    w = d.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values=col); x = (w[a] - w[b]).dropna().groupby(level=["ds", "task"]).mean()
    return x
def est(x, drop=None):
    f = pd.Series({k: fam[k] for k in x.index}); 
    if drop: x, f = x[f != drop], f[f != drop]
    return x.mean(), x.groupby(f).mean().mean()
def boot(x, drop=None, B=10000):
    f = pd.Series({k: fam[k] for k in x.index}); 
    if drop: x, f = x[f != drop], f[f != drop]
    g = {k: v.values for k, v in x.groupby(f)}; names = list(g); tw, fw = [], []
    for _ in range(B):
        ch = [names[i] for i in rng.integers(0, len(names), len(names))]; parts = [g[c][rng.integers(0, len(g[c]), len(g[c]))] for c in ch]
        tw.append(np.concatenate(parts).mean()); fw.append(np.mean([p.mean() for p in parts]))
    return [np.percentile(tw, [2.5, 97.5]), np.percentile(fw, [2.5, 97.5])]
def rep(name, x):
    if len(x) == 0: P(f"{name}: no tasks"); return None
    t, f = est(x); ci = boot(x); P(f"{name} (n tasks {len(x)}, families {x.groupby([fam[k] for k in x.index]).ngroups}): task-weighted {t:+.4f} [{ci[0][0]:+.4f},{ci[0][1]:+.4f}]; family-weighted {f:+.4f} [{ci[1][0]:+.4f},{ci[1][1]:+.4f}]"); return f, ci[1]
def tree(r):
    if r is None: return "n/a"
    lo = r[1][0]; return "improved detection (lower bound > 0)" if lo > 0 else ("non-inferiority plus budget preservation (lower bound > -0.03)" if lo > -0.03 else "budget preservation only; restrict recommendation")
H, D = "hpp@sr", "de_cusum@sr"
for panel, df, delays in (("INJECTED-PREFIX panel (delays 25, 100)", pre, [25, 100]), ("CHRONOLOGICAL panel (delays 25, 100)", chr_, [25, 100]), ("CHRONOLOGICAL panel (delay 0)", chr_, [0])):
    P(f"\n## {panel}: hpp - de_cusum natural-stream detection (alarm at or after the prefix)")
    x = per_task(df, "nat_alarm", H, D, delays); xi = x[[k in inf for k in x.index]]
    ra = rep("all eligible tasks", x); ri = rep("informative tasks", xi); P("decision (informative, family-weighted): " + tree(ri))
    if len(xi):
        P("per family (informative): " + ", ".join(f"{f} {v:+.3f} ({(pd.Series({k: fam[k] for k in xi.index}) == f).sum()} tasks)" for f, v in xi.groupby([fam[k] for k in xi.index]).mean().items()))
        for f in sorted(set(fam[k] for k in xi.index)):
            if xi.groupby([fam[k] for k in xi.index]).ngroups > 1: t, fw = est(xi, drop=f); P(f"  leave out {f}: task-weighted {t:+.4f}, family-weighted {fw:+.4f}")
    if panel.startswith("INJ"):
        for col, nm in (("rem_at_prefix_end", "remaining budget at prefix end"),):
            r = per_task(df, col, H, D, delays); rep(f"{nm}, all tasks", r); rep(f"{nm}, informative", r[[k in inf for k in r.index]])
        P("prefix budget exhaustion rate (delay 25/100, natural): " + ", ".join(f"{a} {g.exh_pre.mean():.3f}" for a, g in df[(df['null'] == 0)].groupby("arm")) + "; arm exhausted at any time: " + ", ".join(f"{a} {g.exhausted.mean():.3f}" for a, g in df[(df['null'] == 0)].groupby("arm")))
    P("mean detection rate by arm: " + ", ".join(f"{a} {g.nat_alarm.mean():.3f}" for a, g in df[(df['null'] == 0) & df.delay.isin(delays) & (df.arm != 'full_feedback@sr')].groupby("arm")))
P("\n## Validity")
for nm, df in (("prefix", pre), ("chronological", chr_)):
    for a, g in df[(df["null"] == 0) & (df.arm != "full_feedback@sr")].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"  {nm}: pre-natural false alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
    for a, g in df[df["null"] == 1].groupby("arm"): k, n = int(g.alarm.ge(0).sum()), len(g); P(f"  {nm}: sign-flipped null alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
