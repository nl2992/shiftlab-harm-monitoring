"""Protocol 27 analysis. Usage: p27.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
FAM = {"bank": "finance", "eeg": "sensor", "electricity": "energy", "covertype": "transport", "gas": "sensor"}
print("rows", len(d), "violations", int(d.viol.sum()), "task-types", d.groupby(["task", "utype"]).ngroups, "tasks", d.task.nunique())
print("benign-update alarms by update type and arm:"); print(d.pivot_table(index="utype", columns="arm", values="pre_alarm", aggfunc="sum")); print("(runs per arm and type:", d[d.arm == "hpp@sr"].groupby("utype").size().to_dict(), ")")
p = d.pivot_table(index=["task", "utype", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end"])
def cluster(col, b):
    x = (p[col]["hpp@sr"] - p[col][b]).dropna(); per = x.groupby(level="task").mean(); tasks = list(per.index); v = per.values; fam = np.array([FAM[t.split(":")[0]] for t in tasks])
    def est(idx): vv, ff = v[idx], fam[idx]; return vv.mean(), np.mean([vv[ff == f].mean() for f in np.unique(ff)])
    B = np.array([est(rng.integers(0, len(v), len(v))) for _ in range(20000)]); e = est(np.arange(len(v)))
    return e, np.percentile(B, [2.5, 97.5], axis=0), dict(zip(tasks, np.round(v, 3)))
for col, nm in (("rem_at_prefix_end", "budget left at the change"), ("nat_alarm", "detection after the change")):
    for b in ("de_cusum@sr", "fixed_reserve@sr"):
        e, ci, per = cluster(col, b); print(f"{nm}: hpp - {b}: task-weighted {e[0]:+.3f} [{ci[0][0]:+.3f},{ci[1][0]:+.3f}], family-weighted {e[1]:+.3f} [{ci[0][1]:+.3f},{ci[1][1]:+.3f}]")
        if b == "de_cusum@sr": print("   per task:", per)
print("per update type, hpp - de: ", {u: (round(float((p["rem_at_prefix_end"]["hpp@sr"] - p["rem_at_prefix_end"]["de_cusum@sr"]).xs(u, level="utype").mean()), 3), round(float((p["nat_alarm"]["hpp@sr"] - p["nat_alarm"]["de_cusum@sr"]).xs(u, level="utype").mean()), 3)) for u in ("U1", "U2", "U3")}, "(budget, detection)")
