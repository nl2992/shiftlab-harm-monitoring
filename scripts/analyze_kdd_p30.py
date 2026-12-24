"""Protocol 30 analysis. Usage: analyze_kdd_p30.py p30_tasks.csv p28_rep.csv.gz p29_tasks.csv.gz"""
import json, sys, numpy as np, pandas as pd
rng = np.random.default_rng(1)
FAM = {"bank": "finance", "eeg": "sensor", "gas": "sensor", "electricity": "energy", "eia": "energy", "eia30": "energy", "covertype": "transport"}
n30 = pd.read_csv(sys.argv[1]); old = pd.concat([pd.read_csv(sys.argv[2]), pd.read_csv(sys.argv[3])], ignore_index=True)
for d in (n30, old): d["arm"] = d.arm.str.replace("@sr", "")
if "utype" not in n30: n30["utype"] = "OW"
print("P30 rows", len(n30), "violations", int(n30.viol.sum()), "tasks", n30.task.nunique(), "| reused rows", len(old), "violations", int(old.viol.sum()), "tasks", old.task.nunique())
rate002 = set(json.load(open("docs/kdd_p30_eligible.json"))["tasks_rate002"])
def per_task(d, col):
    p = d[d.arm.isin(["hpp", "de_cusum"])].pivot_table(index=["task", "utype", "delay", "budget", "rep"], columns="arm", values=col)
    return (p["hpp"] - p["de_cusum"]).dropna().groupby(level="task").mean()
def boot(v, tasks, label):
    fam = np.array([FAM[t.split(":")[0]] for t in tasks]); v = np.asarray(v)
    def est(i): return v[i].mean(), np.mean([v[i][fam[i] == f].mean() for f in np.unique(fam[i])])
    B = np.array([est(rng.integers(0, len(v), len(v))) for _ in range(20000)]); e = est(np.arange(len(v)))
    lo, hi = np.percentile(B[:, 0], [2.5, 97.5]); fl, fh = np.percentile(B[:, 1], [2.5, 97.5])
    print(f"  {label}: {len(v)} tasks task-weighted {e[0]:+.3f} [{lo:+.3f},{hi:+.3f}], family-weighted {e[1]:+.3f} [{fl:+.3f},{fh:+.3f}]; positive on {int((v>0).sum())}/{len(v)}")
    return e[0], lo
res = {}
for col, nm in (("nat_alarm", "detection after the change"), ("rem_at_prefix_end", "budget left at the change")):
    print(nm)
    a = per_task(n30, col); b = per_task(old, col); both = pd.concat([a, b])
    res[(col, "new")] = boot(a.values, list(a.index), "18 new EIA tasks")
    res[(col, "p")] = boot(both.values, list(both.index), "pooled (new + 13 from Protocol 29)")
    s = a[[t in rate002 for t in a.index]]; boot(s.values, list(s.index), "rate >= 0.02 subset of the new tasks")
    print("   per new task:", dict(zip([t.split(':')[1] for t in a.index], np.round(a.values, 3))))
pre = n30[n30.arm.isin(["hpp", "de_cusum", "fixed_reserve"])].groupby("arm").pre_alarm.mean(); print("benign-window alarm rate per arm (new tasks):", pre.round(4).to_dict())
pt, lo = res[("nat_alarm", "p")]; print(f"H30-1 (pooled detection lower bound > 0 and point >= +0.03): {'MET' if lo > 0 and pt >= 0.03 else 'NOT MET'} (point {pt:+.3f}, lower {lo:+.3f})")
bt, bl = res[("rem_at_prefix_end", "new")]; print(f"H30-2 (new-task budget lower > 0.15): {'MET' if bl > 0.15 else 'NOT MET'} (lower {bl:+.3f})")
print(f"H30-3 (0 violations): {'MET' if n30.viol.sum() == 0 else 'NOT MET'}")
print("H30-4 HPP benign-window alarm rate <= DE-CuSum:", 'yes' if pre.get('hpp', 1) <= pre.get('de_cusum', 0) else 'no')
