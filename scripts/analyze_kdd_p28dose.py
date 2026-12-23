"""Protocol 28 part D. Usage: p28_dose.csv"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1); d = pd.read_csv(sys.argv[1])
FAM = {"bank": "finance", "eeg": "sensor", "electricity": "energy", "covertype": "transport", "gas": "sensor"}
print("rows", len(d), "violations", int(d.viol.sum()))
p = d.pivot_table(index=["task", "mult", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end"])
for col, nm in (("rem_at_prefix_end", "budget left at the change"), ("nat_alarm", "detection after the change")):
    x = (p[col]["hpp@sr"] - p[col]["de_cusum@sr"]).dropna().groupby(level=["task", "mult"]).mean().unstack("mult")
    print(nm, "per task (hpp - de) by prefix multiplier:"); print(x.round(3))
    for m in x.columns:
        v = x[m].values; B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(20000)]; print(f"  m={m}: task-weighted {v.mean():+.3f} [{np.percentile(B,2.5):+.3f},{np.percentile(B,97.5):+.3f}]")
    dv = (x[2.0] - x[0.5]).values; B = [dv[rng.integers(0, len(dv), len(dv))].mean() for _ in range(20000)]; print(f"  gain(m=2) - gain(m=0.5): {dv.mean():+.3f} [{np.percentile(B,2.5):+.3f},{np.percentile(B,97.5):+.3f}]")
print("benign-update alarms by multiplier and arm:"); print(d.pivot_table(index="mult", columns="arm", values="pre_alarm", aggfunc="sum"))
