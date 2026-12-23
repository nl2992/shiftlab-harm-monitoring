"""Protocol 29 (docs/kdd_protocol29.md). Usage: promo|tasks OUT.csv [workers]"""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from dataclasses import replace
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPacePending, FixedReserve, run_monitor
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
PC = [dict(scenario=sc, family=f, delay=d) for sc, f, d in itertools.product(("benign_then_harm", "benign_burst"), "AC", (25, 100))]
def wp(i):
    c = PC[i]; out = []
    for rep in range(800):
        seed = 99_970_000 + 1000 * i + rep; st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), seed); on = st.onset
        for nm, pol in (("hpp", DELinearPace(**HPP)), ("hpp_pending", DELinearPacePending(**HPP))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=c["delay"], drain=True); al = x.alarm
            out.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return out
INFORMATIVE = [("gas", "1"), ("gas", "2"), ("gas", "4"), ("gas", "5"), ("gas", "6"), ("p15", "eeg:C1"), ("p15", "bank:YES"), ("c5b", "electricity:UP"), ("c5b", "electricity:DOWN"), ("c5b", "covertype:CLS1"), ("c5b", "covertype:CLS2"),
               ("eia", "eia:MIDA"), ("eia", "eia:MIDW"), ("eia", "eia:MISO"), ("eia", "eia:PJM"), ("eia", "eia:TEX"), ("eia", "eia:US48")]
ARMS = {"hpp": (DELinearPace, HPP), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6)), "hpp_pending": (DELinearPacePending, HPP)}
def resolve(ds, t):
    import run_kdd_p15 as P
    for d, tt, i in P.tasks():
        if d == ds and str(tt) == t: return d, tt
    raise KeyError((ds, t))
JOBS = [("covertype:CLS1", "U2"), ("covertype:CLS1", "U3"), ("eia:MIDA", "OW"), ("eia:MIDW", "OW"), ("eia:MISO", "OW"), ("eia:PJM", "OW")]
_pool = {}
def pool(u):
    if u not in _pool: _pool[u] = pd.read_parquet(f"outputs/p29/pool_{u}.parquet")
    return _pool[u]
def wt(a):
    ji, rep = a; t, u = JOBS[ji]; import run_kdd_p15 as P
    ds = [d for d, x in INFORMATIVE if x == t][0]; d, tt = resolve(ds, t); seed = 99_980_000 + 1000 * ji + rep; st0 = P.stream(d, tt, seed, False); n = st0.spec.n
    if u == "OW":
        k = max(int(0.10 * n), 100); win_a = np.asarray(st0.disagree[:k], bool); win_z = np.asarray(st0.cost[:k], float)
    else:
        g = pool(u); g = g[g.target == t].sort_values("index"); win_a = g.disagreement.to_numpy(bool); win_z = g.paired_cost.to_numpy(float); k = len(win_a)
    rate = float(win_a.mean()); Lb = int(np.ceil(0.10 * n / rate)); rng = np.random.default_rng([seed, 29]); starts = rng.integers(0, k - 50, int(np.ceil(Lb / 50))); ix = np.concatenate([np.arange(s, s + 50) for s in starts])[:Lb]; nn = Lb + n
    st = replace(st0, spec=replace(st0.spec, n=nn), disagree=np.concatenate([win_a[ix], st0.disagree]), cost=np.concatenate([win_z[ix], st0.cost]), price=np.concatenate([np.ones(Lb), st0.price]),
                 coins=np.random.default_rng(seed).random(nn), rho=np.zeros(nn), excess=np.zeros(nn)); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for nm, (A, kw) in ARMS.items():
                r = run_monitor(st, A(**kw), budget, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; kk = min(Lb, len(r.queried)); sp = float(st.price[:kk][np.asarray(r.queried)[:kk]].sum())
                rows.append(dict(task=t, utype=u, delay=delay, budget=budget, arm=nm, rep=rep, Lb=Lb, n_nat=n, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                                 rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; first = True
    jobs = list(range(len(PC))) if mode == "promo" else [(ji, rep) for ji in range(len(JOBS)) for rep in range(30)]; f = wp if mode == "promo" else wt
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as p:
        for k, ch in enumerate(p.imap_unordered(f, jobs)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; print(f"job {k+1}/{len(jobs)}", flush=True)
    print("DONE", flush=True)
