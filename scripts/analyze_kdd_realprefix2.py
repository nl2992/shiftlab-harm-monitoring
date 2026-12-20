"""Protocol 5 analysis (docs/kdd_realprefix2_protocol.md). Usage: realprefix2.csv [out.txt]. Cluster bootstrap over informative tasks, 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rd = pd.read_csv("artifacts/kdd_raw/realdelay.csv.gz"); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
ff = rd[(rd.arm == "full_feedback@sr") & (rd.delay == 0) & (rd.null == 0)]; inf = set(zip(ff[ff.alarm >= 0].ds, ff[ff.alarm >= 0].task.astype(str)))
df["task"] = df.task.astype(str); df["inf"] = [(a, b) in inf for a, b in zip(df.ds, df.task)]
P(f"informative tasks {len(inf)}; rows {len(df)}; budget violations {int(df.viol.sum())}")
def tm(sub, col, a, b):
    w = sub.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values=col); return (w[a] - w[b]).dropna().groupby(level=["ds", "task"]).mean()
def cb(x, B=10000):
    v = x.values; n = len(v); m = np.array([v[rng.integers(0, n, n)].mean() for _ in range(B)]); return v.mean(), *np.percentile(m, [2.5, 97.5])
f3 = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
core = df[(df["null"] == 0) & df.inf & df.delay.isin([25, 100])]; two = core[core.arm.isin(["hpp@sr", "de_cusum@sr"])]
x = tm(two, "nat_alarm", "hpp@sr", "de_cusum@sr"); t = cb(x); P(f"H-Q1 natural-stream detection hpp - de_cusum: {f3(t)}  lower>-0.03: {t[1] > -0.03}  lower>0: {t[1] > 0}")
byd = x.groupby(level="ds").mean(); P("H-Q3 per-domain: " + ", ".join(f"{k} {v:+.4f}" for k, v in byd.items()) + f" | positive domains {int((byd > 0).sum())} of {len(byd)}")
r = tm(two, "rem_at_prefix_end", "hpp@sr", "de_cusum@sr"); t = cb(r); P(f"H-Q2 remaining budget at prefix end hpp - de_cusum: {f3(t)}  lower>0: {t[1] > 0}")
for b in (0.05, 0.10): s = two[two.budget == b]; P(f"desc budget {b}: detection {f3(cb(tm(s, 'nat_alarm', 'hpp@sr', 'de_cusum@sr')))}; remaining {f3(cb(tm(s, 'rem_at_prefix_end', 'hpp@sr', 'de_cusum@sr')))}")
s0 = df[(df["null"] == 0) & df.inf & (df.delay == 0) & df.arm.isin(["hpp@sr", "de_cusum@sr"])]; P(f"desc delay 0 detection {f3(cb(tm(s0, 'nat_alarm', 'hpp@sr', 'de_cusum@sr')))}")
s = core[core.arm.isin(["hpp@sr", "fixed_reserve@sr"])]; P(f"desc detection hpp - fixed_reserve {f3(cb(tm(s, 'nat_alarm', 'hpp@sr', 'fixed_reserve@sr')))}")
P("desc prefix exhaustion rate (informative, delay 25): " + ", ".join(f"{a} {g.exh_pre.mean():.3f}" for a, g in core[core.delay == 25].groupby("arm")))
P("desc mean detection rate by arm: " + ", ".join(f"{a} {g.nat_alarm.mean():.3f}" for a, g in core.groupby("arm")))
P("H-Q4 validity")
for a, g in df[df["null"] == 0].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"  prefix false alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
for a, g in df[df["null"] == 1].groupby("arm"): k, n = int((g.pre_alarm + g.nat_alarm).sum()), len(g); P(f"  sign-flipped null alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_realprefix2_raw.txt", "w").write("\n".join(out) + "\n")
