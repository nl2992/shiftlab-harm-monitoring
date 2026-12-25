"""Protocol 33 (docs/kdd_protocol33.md). Usage: OUT.csv [workers] [pilot]. Seeds 103,000,000 + 1000*task_index + rep, 20 reps.
Injected benign prefix (rate 0.41, zero excess) of length Lb solving prefix demand / budget = m on the total horizon, before each informative real stream."""
import json, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import run_kdd_p15 as P15
import run_kdd_p30 as P30
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPacePending, FixedReserve, run_monitor
RHO = 0.41; BASE = 103_000_000; REPS = 20
ARMS = {"hpp": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0)), "hpp_pending": (DELinearPacePending, dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6))}
GRID = [(0.05, m) for m in (0.5, 1, 2, 4)] + [(0.10, m) for m in (0.5, 1, 2)] + [(0.20, m) for m in (0.5, 1)]
INFORMATIVE = {"1", "2", "4", "5", "6", "bank:YES", "covertype:CLS1", "covertype:CLS2", "eeg:C1", "eia:MIDA", "eia:MIDW", "eia:MISO", "eia:PJM", "eia:TEX", "eia:US48", "electricity:DOWN", "electricity:UP"}
def task_list():
    T = [(ds, t) for ds, t, _ in P15.tasks() if str(t) in INFORMATIVE]
    T += [("p30", t) for t in json.load(open("docs/kdd_p30_eligible.json"))["tasks"]]
    return [(ds, t, i) for i, (ds, t) in enumerate(T)]
def base_stream(ds, t, seed):
    return P30.make(t, seed) if ds == "p30" else P15.stream(ds, t, seed, False)
def prefixed(st, seed, b, m):
    n_nat = st.spec.n; Lb = int(np.ceil(m * b * n_nat / (RHO - m * b))); rng = np.random.default_rng([seed, 7]); dis = rng.random(Lb) < RHO; price = rng.choice(st.val_price, Lb); n = Lb + n_nat
    return replace(st, spec=replace(st.spec, n=n), disagree=np.concatenate([dis, st.disagree]), cost=np.concatenate([np.zeros(Lb), st.cost]), price=np.concatenate([price, st.price]),
                   coins=np.random.default_rng(seed).random(n), rho=np.zeros(n), excess=np.zeros(n)), Lb
def work(a):
    ds, t, ti, rep = a; seed = BASE + 1000 * ti + rep; st0 = base_stream(ds, t, seed); rows = []
    for b, m in GRID:
        st, Lb = prefixed(st0, seed, b, m)
        demand = float((st.disagree[:Lb] * st.price[:Lb]).sum() / (b * float(np.mean(st.val_price)) * st.spec.n))
        for delay in (25, 100):
            for nm, (A, kw) in ARMS.items():
                r = run_monitor(st, A(**kw), b, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; k = min(Lb, len(r.queried)); sp = float(st.price[:k][np.asarray(r.queried)[:k]].sum())
                rows.append(dict(src=ds, task=str(t), budget=b, m=m, delay=delay, arm=nm, rep=rep, Lb=Lb, n_nat=st0.spec.n, ratio=demand, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                                 rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    pilot = len(sys.argv) > 3 and sys.argv[3] == "pilot"; T = task_list(); print(len(T), "tasks", flush=True)
    jobs = [(T[0][0], T[0][1], T[0][2], 0)] if pilot else [(ds, t, i, rep) for ds, t, i in T for rep in range(REPS)]
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs)):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"job {k+1}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
