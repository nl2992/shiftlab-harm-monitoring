"""Post-hoc pooled real-update analysis: Protocols 21, 23 and 27 (task as cluster; each task's mean over its protocol-strata; no new runs)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
FAM = {"bank": "finance", "eeg": "sensor", "electricity": "energy", "covertype": "transport", "gas": "sensor"}
per = {}
for f in ("p21", "p23", "p27"):
    d = pd.read_csv(f"artifacts/kdd_raw/{f}.csv.gz"); p = d.pivot_table(index=["task", "delay", "budget", "rep"] + (["utype"] if "utype" in d else []), columns="arm", values=["nat_alarm", "rem_at_prefix_end"])
    for col in ("nat_alarm", "rem_at_prefix_end"):
        x = (p[col]["hpp@sr"] - p[col]["de_cusum@sr"]).dropna().groupby(level="task").mean()
        for t, v in x.items(): per.setdefault((t, col), []).append(v)
tasks = sorted({t for t, _ in per}); fam = np.array([FAM[t.split(":")[0]] for t in tasks])
for col, nm in (("rem_at_prefix_end", "budget left at the change"), ("nat_alarm", "detection after the change")):
    v = np.array([np.mean(per[(t, col)]) for t in tasks])
    def est(i): return v[i].mean(), np.mean([v[i][fam[i] == f].mean() for f in np.unique(fam[i])])
    B = np.array([est(rng.integers(0, len(v), len(v))) for _ in range(20000)]); e = est(np.arange(len(v)))
    print(f"{nm}: {len(tasks)} tasks, task-weighted {e[0]:+.3f} [{np.percentile(B[:,0],2.5):+.3f},{np.percentile(B[:,0],97.5):+.3f}], family-weighted {e[1]:+.3f} [{np.percentile(B[:,1],2.5):+.3f},{np.percentile(B[:,1],97.5):+.3f}]; tasks with positive difference {int((v>0).sum())}/{len(v)}")
