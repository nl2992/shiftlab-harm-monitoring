"""Diagnosis of electricity:UP (ARIS round 3 item 3): labels bought and alarm timing in the natural segment, HPP vs DE-CuSum (Protocol 15 prefix design, seeds 98.8M block)."""
import sys, numpy as np
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import run_kdd_p15 as P, run_kdd_accel_real as AR
from shiftlab.kdd.monitor import run_monitor, FullFeedback
ti = [i for ds, t, i in P.tasks() if t == "electricity:UP"][0]
print("task_index", ti)
for delay in (25, 100):
    for budget in (0.05, 0.10):
        agg = {k: [] for k in ("hpp@sr", "de_cusum@sr")}
        for rep in range(20):
            seed = P.BASE + 1000 * ti + rep; st0 = P.stream("c5b", "electricity:UP", seed, False); st, Lb = AR.prefix_stream(st0, seed); nn = st0.spec.n
            for name in agg:
                A, kw = P.ARMS[name]; r = run_monitor(st, A(**kw), budget, engine="sr", delay=delay, drain=True, record=True); q = np.asarray(r.queried)[:len(st.disagree)]
                nat_dis = float(st.disagree[Lb:].sum()); bought = float(q[Lb:].sum()); al = r.alarm
                agg[name].append((bought, nat_dis, float(q[Lb:].mean()), -1 if al is None or al < Lb else al - Lb, r.t_exhaust is not None))
        for name, v in agg.items():
            v = np.array(v, float); det = v[:, 3] >= 0
            print(f"delay {delay} budget {budget} {name:12s} natural disagreements {v[:,1].mean():.0f} labels bought in natural segment {v[:,0].mean():.0f} (rate {v[:,2].mean():.4f}) detect {det.mean():.2f} median alarm delay {np.median(v[det,3]) if det.any() else float('nan'):.0f} exhausted {v[:,4].mean():.2f}")
ff = run_monitor(st, FullFeedback(), 0.1, engine="sr", delay=0, drain=True); print("full feedback alarm (natural index)", ff.alarm - Lb if ff.alarm else None, "natural events", nn)
