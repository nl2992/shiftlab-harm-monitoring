"""Protocol 13 real-panel analysis (H-A5, H-A4, H-A6 real counterpart). Usage: reserve_confirm_real.csv [out.txt]. Informative tasks (full-feedback alarm at delay 0), delays 25/100, task-cluster bootstrap, 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rd = pd.read_csv("artifacts/kdd_raw/realdelay.csv.gz"); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
ff = rd[(rd.arm == "full_feedback@sr") & (rd.delay == 0) & (rd.null == 0) & (rd.alarm >= 0)]; inf = set(zip(ff.ds, ff.task.astype(str)))
df["task"] = df.task.astype(str); df["inf"] = [(a, b) in inf for a, b in zip(df.ds, df.task)]
P(f"informative tasks {len(inf)}; rows {len(df)}; budget violations {int(df.viol.sum())}")
def tm(sub, col, a, b):
    w = sub.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values=col); return (w[a] - w[b]).dropna().groupby(level=["ds", "task"]).mean()
def cb(x, B=10000):
    v = x.values; n = len(v); m = np.array([v[rng.integers(0, n, n)].mean() for _ in range(B)]); return v.mean(), *np.percentile(m, [2.5, 97.5])
f3 = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
A, H, D = "hpp_accel@sr", "hpp@sr", "de_cusum@sr"
core = df[(df["null"] == 0) & df.inf & df.delay.isin([25, 100])]
t = cb(tm(core, "nat_alarm", A, H)); P(f"H-A5 natural detection accel - hpp: {f3(t)}  lower>-0.03: {t[1] > -0.03}")
t = cb(tm(core, "rem_at_prefix_end", A, H)); P(f"H-A5 remaining budget at prefix end accel - hpp: {f3(t)}  lower>-0.05: {t[1] > -0.05}")
t = cb(tm(core, "nat_alarm", A, D)); P(f"H-A6 (real) natural detection accel - de_cusum: {f3(t)}  lower>0: {t[1] > 0}")
t = cb(tm(core, "nat_alarm", H, D)); P(f"   (hpp - de_cusum for reference: {f3(t)})")
for b in (0.05, 0.10): s = core[core.budget == b]; P(f"desc budget {b}: accel-hpp detection {f3(cb(tm(s, 'nat_alarm', A, H)))}; remaining {f3(cb(tm(s, 'rem_at_prefix_end', A, H)))}")
x = tm(core, "nat_alarm", A, H); P("per-domain accel - hpp detection: " + ", ".join(f"{k} {v:+.4f}" for k, v in x.groupby(level="ds").mean().items()))
e = core[core.ds.astype(str).str.contains("elec")]
if len(e): P(f"electricity-UP tasks accel - hpp detection: {f3(cb(tm(e, 'nat_alarm', A, H)))}")
P("desc mean detection by arm: " + ", ".join(f"{a} {g.nat_alarm.mean():.3f}" for a, g in core.groupby("arm")))
P("H-A4 validity")
for a, g in df[df["null"] == 0].groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"  prefix false alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
for a, g in df[df["null"] == 1].groupby("arm"): k, n = int((g.pre_alarm + g.nat_alarm).sum()), len(g); P(f"  sign-flipped null alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_reserve_real_raw.txt", "w").write("\n".join(out) + "\n")
