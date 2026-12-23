"""Protocol 29 part G: pool the 8 Protocol-27 tasks (Protocol 28 replication data) with the 5 new eligible tasks. Usage: p28_rep.csv p29_tasks.csv"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1)
FAM = {"bank": "finance", "eeg": "sensor", "gas": "sensor", "electricity": "energy", "eia": "energy", "covertype": "transport"}
a = pd.read_csv(sys.argv[1]); b = pd.read_csv(sys.argv[2]); d = pd.concat([a, b], ignore_index=True); d["arm"] = d.arm.str.replace("@sr", "")
print("rows", len(d), "violations", int(d.viol.sum()), "tasks", d.task.nunique(), sorted(d.task.unique()))
print("ineligible informative tasks (outcome-free): electricity:DOWN, gas:6, eia:TEX, eia:US48")
p = d.pivot_table(index=["task", "utype", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end"])
for col, nm in (("rem_at_prefix_end", "budget left at the change"), ("nat_alarm", "detection after the change")):
    x = (p[col]["hpp"] - p[col]["de_cusum"])
    # arm names differ between files: harmonise
    x = x.dropna().groupby(level="task").mean()
    tasks = list(x.index); v = x.values; fam = np.array([FAM[t.split(":")[0]] for t in tasks])
    def est(i): return v[i].mean(), np.mean([v[i][fam[i] == f].mean() for f in np.unique(fam[i])])
    B = np.array([est(rng.integers(0, len(v), len(v))) for _ in range(20000)]); e = est(np.arange(len(v)))
    print(f"{nm}: {len(v)} tasks task-weighted {e[0]:+.3f} [{np.percentile(B[:,0],2.5):+.3f},{np.percentile(B[:,0],97.5):+.3f}], family-weighted {e[1]:+.3f} [{np.percentile(B[:,1],2.5):+.3f},{np.percentile(B[:,1],97.5):+.3f}]; positive on {int((v>0).sum())}/{len(v)}")
    print("   per task:", dict(zip(tasks, np.round(v, 3))))
