"""Protocol 13 real panel (docs/kdd_reserve_confirm_protocol.md); derived from protocol 5: budget-scaled benign prefix before real streams, horizon-paced pausing vs DE-CuSum. Usage: OUT.csv [workers] (protocol 8). Seeds 94,500,000 + 1000*task_index + rep."""
import os, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_realdelay as RD
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPaceReserveAccel, FixedReserve, run_monitor
RHO_BURST = 0.41; SCALE = 1.0
ARMS = {"hpp@sr": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0), "sr"), "hpp_accel@sr": (DELinearPaceReserveAccel, dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.01, mult=4.0, reserve_frac=0.5), "sr"), "de_cusum@sr": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5), "sr"),
        "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr")}
def prefix_stream(st, seed):
    n_nat = st.spec.n; Lb = int(min(n_nat, np.ceil(SCALE * 0.10 * n_nat / RHO_BURST)))  # burst carries about the 10% budget in disagreements
    rng = np.random.default_rng([seed, 7]); dis = rng.random(Lb) < RHO_BURST; price = rng.choice(st.val_price, Lb); n = Lb + n_nat
    return replace(st, spec=replace(st.spec, n=n), disagree=np.concatenate([dis, st.disagree]), cost=np.concatenate([np.zeros(Lb), st.cost]), price=np.concatenate([price, st.price]),
                   coins=np.random.default_rng(seed).random(n), rho=np.zeros(n), excess=np.zeros(n)), Lb
def work(a):
    ds, target, ti, rep, null = a; seed = 94_500_000 + 1000 * ti + rep
    st0 = RD.MOD[ds].make("gas" if ds == "gas" else ("unsw" if ds == "unsw" else ds), target, seed, null); st, Lb = prefix_stream(st0, seed); rows = []
    for delay in ((25,) if null else (0, 25, 100)):
        for budget in (0.05, 0.10):
            for name, (P, kw, eng) in ARMS.items():
                r = run_monitor(st, P(**kw), budget, engine=eng, delay=delay, drain=True, record=True); k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum()); al = r.alarm
                rows.append(dict(ds=ds, task=str(target), null=int(null), delay=delay, budget=budget, arm=name, rep=rep, Lb=Lb, n_nat=st0.spec.n, alarm=-1 if al is None else al, pre_alarm=int(al is not None and al < Lb),
                                 nat_alarm=int(al is not None and al >= Lb), rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget,
                                 exh_pre=int(r.t_exhaust is not None and r.t_exhaust < Lb), spent_frac=r.spent / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    T = RD.tasks(); jobs = [(ds, t, i, rep, False) for ds, t, i in T for rep in range(40)] + [(ds, t, i, rep, True) for ds, t, i in T for rep in range(20)]
    out = sys.argv[1]; first = True; n = 0
    if os.path.exists(out) and os.path.getsize(out) > 0:
        d = pd.read_csv(out, usecols=["ds", "task", "null", "rep"]).drop_duplicates(); seen = set(zip(d.ds, d.task.astype(str), d["null"], d.rep)); first = False
        jobs = [j for j in jobs if (j[0], str(j[1]), int(j[4]), j[3]) not in seen]
    print(len(T), "tasks", len(jobs), "jobs", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 9) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 50 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
