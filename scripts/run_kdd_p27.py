"""Protocol 27 (docs/kdd_updates_protocol.md). Usage: OUT.csv [workers]."""
import sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import run_kdd_p15 as P
from shiftlab.kdd.monitor import run_monitor
BASE = 99_910_000; REPS = 20
EL = {"U1": ["bank:YES", "eeg:C1", "electricity:UP", "covertype:CLS2", "gas:1", "gas:2", "gas:4", "gas:5"], "U2": ["bank:YES", "eeg:C1", "electricity:UP", "covertype:CLS2", "gas:4", "gas:5"], "U3": ["eeg:C1", "covertype:CLS2", "gas:1", "gas:2", "gas:4"]}
CELLS = [(u, t) for u in ("U1", "U2", "U3") for t in EL[u]]
_pool = {}
def pool(u):
    if u not in _pool: _pool[u] = pd.read_parquet(f"outputs/p27/pool_{u}.parquet")
    return _pool[u]
def natural(t, seed):
    dom, name = t.split(":")
    if dom in ("bank", "eeg"): return P.stream("p15", t, seed, False)
    if dom in ("electricity", "covertype"): return P.stream("c5b", t, seed, False)
    return P.stream("gas", int(name), seed, False)
def prefix_stream(st, seed, u, t):
    g = pool(u); g = g[g.target == t].sort_values("index"); a = g.disagreement.to_numpy(bool); z = g.paired_cost.to_numpy(float)
    n_nat = st.spec.n; Lb = int(np.ceil(0.10 * n_nat / max(a.mean(), 1e-9))); rng = np.random.default_rng([seed, 27]); nb = int(np.ceil(Lb / 50)); starts = rng.integers(0, len(a) - 50, nb)
    ix = np.concatenate([np.arange(s, s + 50) for s in starts])[:Lb]; n = Lb + n_nat
    return replace(st, spec=replace(st.spec, n=n), disagree=np.concatenate([a[ix], st.disagree]), cost=np.concatenate([z[ix], st.cost]), price=np.concatenate([np.ones(Lb), st.price]),
                   coins=np.random.default_rng(seed).random(n), rho=np.zeros(n), excess=np.zeros(n)), Lb
def work(args):
    ci, rep = args; u, t = CELLS[ci]; seed = BASE + 1000 * ci + rep; st0 = natural(t, seed); st, Lb = prefix_stream(st0, seed, u, t); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for name, (A, kw) in P.ARMS.items():
                r = run_monitor(st, A(**kw), budget, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; k = min(Lb, len(r.queried)); sp = float(st.price[:k][np.asarray(r.queried)[:k]].sum())
                rows.append(dict(task=t, utype=u, delay=delay, budget=budget, arm=name, rep=rep, Lb=Lb, n_nat=st0.spec.n, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                                 rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, exh_pre=int(r.t_exhaust is not None and r.t_exhaust < Lb), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    jobs = [(ci, rep) for ci in range(len(CELLS)) for rep in range(REPS)]; first = True
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs)):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; print(f"job {k+1}/{len(jobs)}", flush=True)
    print("DONE", flush=True)
