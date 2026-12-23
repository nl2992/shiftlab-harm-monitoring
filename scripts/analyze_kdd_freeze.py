"""Protocol 25 analysis. Usage: synth.csv elec.csv panel.csv"""
import sys, numpy as np, pandas as pd
s = pd.read_csv(sys.argv[1]); e = pd.read_csv(sys.argv[2]); pn = pd.read_csv(sys.argv[3]); rng = np.random.default_rng(1)
print("violations", int(s.viol.sum() + e.viol.sum() + pn.viol.sum()), "synthetic pre-onset alarms", s[s.scenario != "benign_burst"].groupby("arm").pre_alarm.sum().to_dict(), "elec pre-alarms", e.groupby("arm").pre_alarm.sum().to_dict(), "panel pre-alarms", int(pn.pre_alarm.sum()))
print("H-F1 electricity-UP detection:", e.groupby("arm").nat_alarm.mean().round(3).to_dict(), "by cell:", e[e.arm == "hpp_freeze"].groupby(["delay", "budget"]).nat_alarm.mean().round(2).to_dict())
def paired(p, a, b):
    x = (p[a] - p[b]).dropna().values; m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
late = s[s.scenario == "benign_then_harm"].pivot_table(index=["family", "mech", "mean", "budget", "rep"], columns="arm", values="detected"); ex = s[(s.scenario == "benign_burst") & (s.budget == 0.10)].pivot_table(index=["family", "mech", "mean", "rep"], columns="arm", values="exhausted"); sg = s[s.scenario == "harmful_burst"].pivot_table(index=["family", "mech", "mean", "budget", "rep"], columns="arm", values="detected")
print("H-F2 later det freeze - hpp %+.3f [%+.3f,%+.3f]; freeze - de %+.3f [%+.3f,%+.3f]; exhaustion(10%%) freeze - hpp %+.3f [%+.3f,%+.3f]; single freeze - hpp %+.3f [%+.3f,%+.3f]" % (*paired(late, "hpp_freeze", "hpp"), *paired(late, "hpp_freeze", "de"), *paired(ex, "hpp_freeze", "hpp"), *paired(sg, "hpp_freeze", "hpp")))
print("   levels later det", late.mean().round(3).to_dict(), "exh", ex.mean().round(3).to_dict(), "single", sg.mean().round(3).to_dict())
a = pd.read_csv("artifacts/kdd_raw/p15_prefix.csv.gz"); a = a[(a["null"] == 0) & a.delay.isin([25, 100]) & a.arm.isin(["hpp@sr", "de_cusum@sr"])]; a["task"] = a.task.astype(str); pn["task"] = pn.task.astype(str)
b = pd.concat([a[["ds", "task", "delay", "budget", "arm", "rep", "nat_alarm", "rem_at_prefix_end"]], pn[["ds", "task", "delay", "budget", "arm", "rep", "nat_alarm", "rem_at_prefix_end"]]])
b = b[b.rep < 20]; p = b.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "rem_at_prefix_end"]).dropna()
FAM = {"gas": "sensor", "eeg": "sensor", "unsw": "network", "kdd99": "network", "electricity": "energy", "eia": "energy", "airlines": "transport", "covertype": "transport", "bank": "finance"}
def fam(t, ds): return FAM[(t.split(":")[0] if ds in ("c5b", "p15") else ds)]
def weighted(col, a_, b_, exclude=None):
    x = (p[col][a_] - p[col][b_]); x = x.reset_index(name="d"); 
    if exclude: x = x[x.task != exclude]
    per = x.groupby(["ds", "task"]).d.mean().reset_index(); per["fam"] = [fam(t, ds) for ds, t in zip(per.ds, per.task)]
    def est(idx):
        q = per.iloc[idx]; return q.groupby("fam").d.mean().mean()
    B = np.array([est(rng.integers(0, len(per), len(per))) for _ in range(10000)]); return est(np.arange(len(per))), np.percentile(B, 2.5), np.percentile(B, 97.5), len(per)
for excl in (None, "electricity:UP"):
    print("H-F3 panel", "(16 tasks excluding electricity-UP)" if excl else "(17 tasks)")
    print("   detection freeze - de family-weighted %+.3f [%+.3f,%+.3f] (n=%d); freeze - hpp %+.3f [%+.3f,%+.3f]; budget left freeze - hpp %+.3f [%+.3f,%+.3f]; freeze - de %+.3f [%+.3f,%+.3f]" % (*weighted("nat_alarm", "hpp_freeze@sr", "de_cusum@sr", excl), *weighted("nat_alarm", "hpp_freeze@sr", "hpp@sr", excl)[:3], *weighted("rem_at_prefix_end", "hpp_freeze@sr", "hpp@sr", excl)[:3], *weighted("rem_at_prefix_end", "hpp_freeze@sr", "de_cusum@sr", excl)[:3]))
print("panel mean detection by arm:", p["nat_alarm"].mean().round(3).to_dict())
