"""Protocol 29 part F. Usage: FILE"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1); d = pd.read_csv(sys.argv[1])
def ci(v): b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(10000)]; return f"{v.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]"
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms", d.groupby("arm").pre_alarm.sum().to_dict())
for sc, col, nm in (("benign_then_harm", "detected", "later-episode detection"), ("benign_burst", "exhausted", "benign-burst exhaustion")):
    p = d[d.scenario == sc].pivot_table(index=["family", "delay", "rep"], columns="arm", values=col)
    for f in "AC":
        q = p.xs(f, level="family"); print(f"{nm} family {f}: hpp {q.hpp.mean():.3f} pending {q.hpp_pending.mean():.3f}; pending - hpp pooled over delays {ci((q.hpp_pending-q.hpp).values)}")
        for dl in (25, 100): x = q.xs(dl, level="delay"); print(f"    delay {dl}: {ci((x.hpp_pending-x.hpp).values)}")
