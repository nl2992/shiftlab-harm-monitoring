"""Protocol 7 runner (docs/kdd_criteo_protocol.md, amendments 1-3). Usage: OUT.csv [workers]. Env CRITEO_SUFFIX=_w7. Seeds 92,000,000 + 1000*task_index + rep."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import criteo_streams as C
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPaceAccel, FixedReserve, run_monitor
ARMS = {"hpp": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6)),
        "hpp_accel": (DELinearPaceAccel, dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0))}
NREP, NNULL = 2, 4
def work(a):
    task, ti, rep, null = a; seed = 92_000_000 + 1000 * ti + rep + (500 if null else 0); rows = []
    for timing in ("fixed", "actual"):
        st, dl, Lb = C.make(task, seed, null, timing=timing, prefix=True)
        for budget in (0.05, 0.10):
            for nm, (P, kw) in ARMS.items():
                r = run_monitor(st, P(**kw), budget, engine="sr", delays=dl, drain=True, record=True); k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum()); al = r.alarm
                rows.append(dict(task=task, variant=task.split(":")[1], campaign=task.split(":")[0], null=int(null), timing=timing, budget=budget, arm=nm, rep=rep, Lb=Lb, n=st.spec.n, alarm=-1 if al is None else al, pre_alarm=int(al is not None and al < Lb),
                                 nat_alarm=int(al is not None and al >= Lb), rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget, exh_pre=int(r.t_exhaust is not None and r.t_exhaust < Lb), spent_frac=r.spent / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    T = C.tasks(); jobs = [(t, i, rep, False) for t, i in T for rep in range(NREP)] + [(t, i, rep, True) for t, i in T for rep in range(NNULL)]
    out = sys.argv[1]; first = True; n = 0
    if os.path.exists(out) and os.path.getsize(out) > 0:
        d = pd.read_csv(out, usecols=["task", "null", "rep"]).drop_duplicates(); seen = set(zip(d.task, d["null"], d.rep)); first = False; jobs = [j for j in jobs if (j[0], int(j[3]), j[2]) not in seen]
    print(len(T), "tasks", len(jobs), "jobs", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 50 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
