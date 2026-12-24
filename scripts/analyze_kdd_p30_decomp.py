"""Protocol 30 decomposition (post-hoc, descriptive; same rows as analyze_kdd_p30.py). Usage: p30_tasks.csv"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(2); d = pd.read_csv(sys.argv[1]); d = d[d.arm.isin(["hpp", "de_cusum"])]
k = ["task", "delay", "budget", "rep"]
p = d.pivot_table(index=k, columns="arm", values=["pre_alarm", "nat_alarm", "rem_at_prefix_end"])
def tb(series):  # task-level bootstrap of task means
    m = series.groupby(level="task").mean().dropna(); v = m.values
    B = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(20000)]); return v.mean(), np.percentile(B, 2.5), np.percentile(B, 97.5), len(v), int((v > 0).sum())
print("in-window alarm scoring: a run whose first alarm falls inside the benign window has nat_alarm = 0 (no detection) and no budget at the change.")
for arm in ("hpp", "de_cusum"): print(f"  in-window alarm rate {arm}: {p['pre_alarm'][arm].mean():.3f}")
both = (p["pre_alarm"]["hpp"] == 0) & (p["pre_alarm"]["de_cusum"] == 0); print(f"  runs with no in-window alarm in either arm: {both.mean():.3f}")
for nm, mask in (("all runs", pd.Series(True, index=p.index)), ("no in-window alarm in either arm", both)):
    x = p[mask]; print(nm, "n", len(x))
    for col, lab in (("nat_alarm", "detection"), ("rem_at_prefix_end", "budget left")):
        diff = x[col]["hpp"] - x[col]["de_cusum"]; m, lo, hi, nt, pos = tb(diff)
        print(f"   {lab}: hpp {x[col]['hpp'].mean():.3f}, de_cusum {x[col]['de_cusum'].mean():.3f}, difference {m:+.3f} [{lo:+.3f},{hi:+.3f}] over {nt} tasks, positive on {pos}")
# detection among runs with no window alarm: share detecting
