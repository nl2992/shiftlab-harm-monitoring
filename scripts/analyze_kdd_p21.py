"""Protocol 21 analysis. Usage: p21.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "violations", int(d.viol.sum()), "benign-prefix false alarms by arm", d.groupby("arm").pre_alarm.sum().to_dict(), "of", int(len(d)/3))
p = d.pivot_table(index=["task", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end", "exh_pre"]); 
def tw(col, a, b):
    x = (p[col][a] - p[col][b]).dropna(); per = x.groupby(level="task").apply(lambda s: s.values); tasks = list(per.index)
    est = np.mean([v.mean() for v in per]); boots = np.empty(10000)
    for i in range(10000): boots[i] = np.mean([v[rng.integers(0, len(v), len(v))].mean() for v in per])
    return est, np.percentile(boots, 2.5), np.percentile(boots, 97.5), {t: round(v.mean(), 3) for t, v in zip(tasks, per)}
for col, nm in (("rem_at_prefix_end", "budget left at the natural change"), ("nat_alarm", "detection after the change"), ("exh_pre", "exhaustion in prefix")):
    for b in ("de_cusum@sr", "fixed_reserve@sr"):
        e = tw(col, "hpp@sr", b); print(f"{nm}: hpp - {b}: task-weighted {e[0]:+.3f} [{e[1]:+.3f},{e[2]:+.3f}] per task {e[3]}")
print({a: {c: round(d[d.arm == a][c].mean(), 3) for c in ("nat_alarm", "rem_at_prefix_end", "exh_pre")} for a in d.arm.unique()})
print("Lb per task:", d.groupby("task").Lb.first().to_dict())
