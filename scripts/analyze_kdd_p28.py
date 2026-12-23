"""Protocol 28 analysis. Usage: horizon|pending FILE"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1); mode = sys.argv[1]; d = pd.read_csv(sys.argv[2])
def ci(v): b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(5000)]; return f"{v.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]"
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms by arm:", d.groupby("arm").pre_alarm.sum().to_dict())
if mode == "horizon":
    p = d.pivot_table(index=["mech", "ratio", "rep"], columns="arm", values="detected"); df = p.hpp - p.de
    print("HPP - DE later-episode detection, pooled over mechanisms:")
    for r, g in df.groupby(df.index.get_level_values("rep")).mean().groupby(level=0).mean().items(): pass
    pm = df.groupby(level=["ratio", "rep"]).mean()
    for r, g in pm.groupby(level="ratio"): print(f"r={r}: {ci(g.values)}")
    for (m, r), g in df.groupby(level=["mech", "ratio"]): print(f"  {m:12s} r={r}: {ci(g.values)}")
else:
    ex = d[d.scenario == "benign_burst"].groupby(["family", "mech", "mean", "order", "arm"]).exhausted.mean().unstack().round(3); print("benign-burst exhaustion:"); print(ex)
    print("H-C1 (event order = prefix, geometric, mean 100):"); print(ex.xs("prefix", level="order").xs("geometric", level="mech").xs(100, level="mean"))
    p = d[d.scenario == "benign_then_harm"].pivot_table(index=["family", "mech", "mean", "order", "rep"], columns="arm", values="detected")
    print("later-episode detection pooled over geometric/bursty cells, event order:")
    for f in "AC":
        q = p.xs(f, level="family").xs("prefix", level="order"); m = q.groupby(level="rep").mean() if False else q.groupby(level=["mech", "mean"]).mean()
        print(f" family {f}: means", q.mean().round(3).to_dict(), "| hpp_pending - hpp", ci((q.hpp_pending - q.hpp).values), "| hpp_pending - de", ci((q.hpp_pending - q.de).values))
    print("reveal order:")
    for f in "AC":
        q = p.xs(f, level="family").xs("reveal", level="order"); print(f" family {f}: means", q.mean().round(3).to_dict(), "| pending - hpp", ci((q.hpp_pending - q.hpp).values))
