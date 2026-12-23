"""Protocol 19 (docs/kdd_criteo_plant_protocol.md). Usage: OUT.csv [workers]. Env CRITEO_SUFFIX=_w7. Seeds 99,700,000 + 1000*task_index + rep."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import criteo_streams as C
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, FixedReserve, run_monitor
ARMS = {"hpp": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6))}
NREP = 4; P1 = (1 + 0.3 / 0.41) / 6.0
def work(a):
    task, ti, rep = a; seed = 99_700_000 + 1000 * ti + rep; rows = []
    st, dl, Lb = C.make(task, seed, False, timing="actual", prefix=True); n = st.spec.n; onset = Lb
    rng = np.random.default_rng([seed, 11]); w = np.arange(n); win = (w >= onset) & (w < onset + Lb)  # planted harmful burst: same length and disagreement rate as the benign prefix
    st.disagree[win] = rng.random(n)[win] < 0.41; u = rng.random(n); mm = win & st.disagree; st.cost[win] = 0.0; st.cost[mm] = np.where(u[mm] < P1, 5.0, -1.0)
    for budget in (0.05, 0.10):
        for nm, (P, kw) in ARMS.items():
            r = run_monitor(st, P(**kw), budget, engine="sr", delays=dl, drain=True, record=True); al = r.alarm; k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum())
            rows.append(dict(task=task, campaign=task.split(":")[0], variant=task.split(":")[1], budget=budget, arm=nm, rep=rep, Lb=Lb, n=n, onset=onset, alarm=-1 if al is None else int(al), pre_alarm=int(al is not None and al < onset),
                             detected=int(al is not None and al >= onset), rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget, exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    T = C.tasks(); jobs = [(t, i, rep) for t, i in T for rep in range(NREP)]; out = sys.argv[1]; first = True; n = 0
    print(len(T), "tasks", len(jobs), "jobs", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 50 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
