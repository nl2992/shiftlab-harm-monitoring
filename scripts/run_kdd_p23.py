"""Protocol 23 (docs/kdd_natural2_protocol.md; Protocol 21 extended to the Gas Sensor tasks). Usage: OUT.csv [workers]."""
import sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import run_kdd_p15 as P
from shiftlab.kdd.monitor import run_monitor
BASE = 99_870_000; REPS = 30
SEL = [("gas", 1), ("gas", 2), ("gas", 4), ("gas", 5)]
_pool = {}
def pool():
    if "p" not in _pool: _pool["p"] = pd.read_parquet("outputs/p21/benign_gas.parquet")
    return _pool["p"]
def prefix_stream(st, seed, target):
    g = pool(); g = g[g.target == f"gas:{target}"].sort_values("index"); a = g.disagreement.to_numpy(bool); z = g.paired_cost.to_numpy(float)
    n_nat = st.spec.n; Lb = int(np.ceil(0.10 * n_nat / max(a.mean(), 1e-9))); rng = np.random.default_rng([seed, 21]); nb = int(np.ceil(Lb / 50)); starts = rng.integers(0, len(a) - 50, nb)
    ix = np.concatenate([np.arange(s, s + 50) for s in starts])[:Lb]; n = Lb + n_nat
    return replace(st, spec=replace(st.spec, n=n), disagree=np.concatenate([a[ix], st.disagree]), cost=np.concatenate([z[ix], st.cost]), price=np.concatenate([np.ones(Lb), st.price]),
                   coins=np.random.default_rng(seed).random(n), rho=np.zeros(n), excess=np.zeros(n)), Lb
def work(args):
    ti, (ds, t), rep = args; seed = BASE + 1000 * ti + rep; st0 = P.stream(ds, t, seed, False); st, Lb = prefix_stream(st0, seed, t); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for name, (A, kw) in P.ARMS.items():
                r = run_monitor(st, A(**kw), budget, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; k = min(Lb, len(r.queried)); sp = float(st.price[:k][r.queried[:k]].sum())
                rows.append(dict(task=f"gas:{t}", delay=delay, budget=budget, arm=name, rep=rep, Lb=Lb, n_nat=st0.spec.n, alarm=-1 if al is None else al, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                                 rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, exh_pre=int(r.t_exhaust is not None and r.t_exhaust < Lb), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    jobs = [(i, s, rep) for i, s in enumerate(SEL) for rep in range(REPS)]; first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs)):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"job {k+1}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
