"""Protocol 28 part E analysis. Usage: FILE"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1); d = pd.read_csv(sys.argv[1])
def ci(v): b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(5000)]; return f"{v.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]"
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms:", d.groupby("arm").pre_alarm.sum().to_dict(), "of", len(d) // 3, "paths per arm")
def paired(sc, col, sel=None):
    q = d[d.scenario == sc]; p = q.pivot_table(index=["family", "mech", "mean", "rep"], columns="arm", values=col)
    return p if sel is None else p[sel(p.index)]
for sc, col, nm in (("harmful_burst", "detected", "single-episode"), ("harm_recover_harm", "ep1", "first-episode"), ("benign_then_harm", "detected", "later-episode")):
    p = paired(sc, col)
    for f in "AC":
        q = p.xs(f, level="family"); print(f"{nm} family {f}: all six settings pending - hpp {ci((q.hpp_pending-q.hpp).values)}; hpp {q.hpp.mean():.3f} pending {q.hpp_pending.mean():.3f} de {q.de.mean():.3f}")
        c = q.xs("constant", level="mech"); r = q.drop("constant", level="mech"); print(f"    constant: pending - hpp {ci((c.hpp_pending-c.hpp).values)} | random: {ci((r.hpp_pending-r.hpp).values)}")
        print("    hpp_pending - de (all):", ci((q.hpp_pending - q.de).values))
ex = d[d.scenario == "benign_burst"].groupby(["family", "mech", "mean", "arm"]).exhausted.mean().unstack().round(3); print("benign-burst exhaustion:"); print(ex)
