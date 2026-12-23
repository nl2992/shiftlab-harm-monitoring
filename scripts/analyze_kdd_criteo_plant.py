"""Protocol 19 analysis. Usage: criteo_plant.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "tasks", d.task.nunique(), "campaigns", d.campaign.nunique(), "violations", int(d.viol.sum()), "pre-onset alarms", d.groupby("arm").pre_alarm.sum().to_dict())
def boot(x):
    per = x.groupby(level="campaign").mean(); m = per.values[rng.integers(0, len(per), (10000, len(per)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
for bud in ("pooled", 0.05, 0.10):
    g = d if bud == "pooled" else d[d.budget == bud]
    p = g.pivot_table(index=["campaign", "task", "rep", "budget"], columns="arm", values="detected")
    for b in ("de_cusum", "fixed_reserve"):
        print(f"H-P1 budget {bud}: detection hpp - {b}: %+.4f [%+.4f,%+.4f]" % boot(p.hpp - p[b]))
print("\nH-P3 detection by arm and budget:"); print(d.groupby(["budget", "arm"]).detected.mean().round(3).to_string())
r = d.pivot_table(index=["campaign", "task", "rep", "budget"], columns="arm", values="rem_at_prefix_end"); print("\nremaining budget at prefix end by arm:", r.groupby(level="budget").mean().round(3).to_dict())
print("exhausted by arm:", d.groupby(["budget", "arm"]).exhausted.mean().round(3).to_dict())
