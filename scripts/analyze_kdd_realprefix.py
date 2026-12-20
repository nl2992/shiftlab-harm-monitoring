"""Analysis of docs/kdd_realprefix_protocol.md. Usage: realprefix.csv [out.txt]. Cluster bootstrap over informative tasks (resample tasks, then reps), 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rd = pd.read_csv("artifacts/kdd_raw/realdelay.csv.gz"); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
ff = rd[(rd.arm == "full_feedback@sr") & (rd.delay == 0) & (rd.null == 0)]; inf_tasks = set(zip(ff[ff.alarm >= 0].ds, ff[ff.alarm >= 0].task.astype(str)))
df["task"] = df.task.astype(str); df["informative"] = [(a, b) in inf_tasks for a, b in zip(df.ds, df.task)]
P(f"informative tasks (full feedback alarms at delay 0 in the earlier replay): {len(inf_tasks)}; rows {len(df)}; budget violations {int(df.viol.sum())}")
dom = lambda ds: {"gas": "gas", "unsw": "unsw", "eia": "eia", "c5b": "c5b"}[ds]
def tbl(sub, col, a, b):
    w = sub.pivot_table(index=["ds", "task", "variant", "delay", "budget", "rep"], columns="arm", values=col); d = (w[a] - w[b]).dropna()
    return d.groupby(level=["ds", "task"]).mean()  # per-task mean over cells and reps (equal weight per task)
def cboot(task_means, B=10000):
    x = task_means.values; n = len(x); m = np.array([x[rng.integers(0, n, n)].mean() for _ in range(B)]); return x.mean(), *np.percentile(m, [2.5, 97.5])
f3 = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
core = df[(df.null == 0) & df.informative & df.delay.isin([25, 100]) & df.arm.isin(["v2@sr", "de_cusum@sr"])]
tm = tbl(core, "nat_alarm", "v2@sr", "de_cusum@sr"); t = cboot(tm); P(f"H-P1 natural-stream detection v2@sr - de_cusum@sr (informative tasks, delays 25/100, budgets 5/10, both variants): {f3(t)}  lower>0: {t[1] > 0}")
byd = tm.groupby(level="ds").mean(); P("H-P2 per-domain mean difference: " + ", ".join(f"{k} {v:+.4f}" for k, v in byd.items()) + f"  | domains with positive point estimate: {int((byd > 0).sum())} of {len(byd)}")
rem = tbl(core, "rem_at_prefix_end", "v2@sr", "de_cusum@sr"); t = cboot(rem); P(f"H-P3 remaining budget at the prefix end v2@sr - de_cusum@sr: {f3(t)}  lower>0: {t[1] > 0}")
for arm in ("de_cusum@mix", "fixed_reserve@sr", "paced_gate@sr"):
    s = df[(df.null == 0) & df.informative & df.delay.isin([25, 100]) & df.arm.isin(["v2@sr", arm])]; P(f"desc natural-stream detection v2@sr - {arm}: {f3(cboot(tbl(s, 'nat_alarm', 'v2@sr', arm)))}")
s0 = df[(df.null == 0) & df.informative & (df.delay == 0) & df.arm.isin(["v2@sr", "de_cusum@sr"])]; P(f"desc delay 0 natural-stream detection v2@sr - de_cusum@sr: {f3(cboot(tbl(s0, 'nat_alarm', 'v2@sr', 'de_cusum@sr')))}")
P("\nH-P4 validity")
pre = df[(df.null == 0) & (df.arm != "full_feedback@sr")]
for a, g in pre.groupby("arm"): k, n = int(g.pre_alarm.sum()), len(g); P(f"  prefix false alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
for a, g in df[(df.null == 1)].groupby("arm"): k, n = int(g.nat_alarm.sum() + g.pre_alarm.sum()), len(g); P(f"  sign-flipped null alarms {a}: {k}/{n} CP upper {cp(k, n):.4f}")
P(f"\ndesc prefix exhaustion rate by arm (informative, delay 25): " + ", ".join(f"{a} {g.exh_pre.mean():.3f}" for a, g in df[(df.null == 0) & df.informative & (df.delay == 25) & (df.arm != 'full_feedback@sr')].groupby('arm')))
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_realprefix_raw.txt", "w").write("\n".join(out) + "\n")
