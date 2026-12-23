"""Protocol 23 pooled analysis (Protocol 21 + 23 archives). Usage: p21.csv p23.csv"""
import sys, numpy as np, pandas as pd
d = pd.concat([pd.read_csv(sys.argv[1]), pd.read_csv(sys.argv[2])]); d["task"] = d.task.astype(str); rng = np.random.default_rng(1)
FAM = {"bank:YES": "finance", "eeg:C1": "sensor", "electricity:UP": "energy", "covertype:CLS2": "transport"}; d["family"] = d.task.map(lambda t: FAM.get(t, "sensor"))
print("rows", len(d), "violations", int(d.viol.sum()), "tasks", d.task.nunique())
print("benign-update alarms by task and arm (of 120 runs per cell-arm):"); print(d.pivot_table(index="task", columns="arm", values="pre_alarm", aggfunc="sum"))
p = d.pivot_table(index=["task", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end", "exh_pre"])
for col, nm in (("rem_at_prefix_end", "budget left at the change"), ("nat_alarm", "detection after the change"), ("exh_pre", "exhaustion in benign update")):
    for b in ("de_cusum@sr", "fixed_reserve@sr"):
        x = (p[col]["hpp@sr"] - p[col][b]).dropna(); per = x.groupby(level="task").mean(); tasks = list(per.index); v = per.values; fam = np.array([FAM.get(t, "sensor") for t in tasks])
        def est(idx):
            vv, ff = v[idx], fam[idx]; return vv.mean(), np.mean([vv[ff == f].mean() for f in np.unique(ff)])
        B = np.array([est(rng.integers(0, len(v), len(v))) for _ in range(20000)]); e = est(np.arange(len(v)))
        print(f"{nm}: hpp - {b}: task-weighted {e[0]:+.3f} [{np.percentile(B[:,0],2.5):+.3f},{np.percentile(B[:,0],97.5):+.3f}], family-weighted {e[1]:+.3f} [{np.percentile(B[:,1],2.5):+.3f},{np.percentile(B[:,1],97.5):+.3f}]; tasks hpp better {int((v>0.01).sum())}, worse {int((v<-0.01).sum())} of {len(v)}")
        if b == "de_cusum@sr": print("   per task:", {t: round(float(x_), 3) for t, x_ in zip(tasks, v)})
bn = None
