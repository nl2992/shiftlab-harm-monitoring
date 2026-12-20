"""T14/T16: real streams with an INJECTED benign-disagreement prefix before the natural stream (docs/kdd_realprefix_protocol.md).
Usage: OUT.csv [workers]. Seeds 89,000,000 + 1000*task_index + rep."""
import sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_realdelay as RD
from shiftlab.kdd.monitor import FullFeedback, run_monitor
RHO_BURST = 0.41  # same benign burst rate as the synthetic panels
VARIANTS = {"single": [(600, True)], "triple": [(200, True), (200, False), (200, True), (200, False), (200, True)]}  # (length, is_burst)
def prefix_stream(st, variant, seed):
    rng = np.random.default_rng([seed, 7]); base = float(np.mean(st.val_disagree)); dis, price = [], []
    for L, burst in VARIANTS[variant]:
        dis.append(rng.random(L) < (RHO_BURST if burst else base)); price.append(rng.choice(st.val_price, L))
    dis = np.concatenate(dis); price = np.concatenate(price); Lb = len(dis); n = Lb + st.spec.n
    spec = replace(st.spec, n=n)
    return replace(st, spec=spec, disagree=np.concatenate([dis, st.disagree]), cost=np.concatenate([np.zeros(Lb), st.cost]), price=np.concatenate([price, st.price]),
                   coins=np.random.default_rng(seed).random(n), rho=np.zeros(n), excess=np.zeros(n)), Lb
def work(a):
    ds, target, ti, rep, null, variant = a; seed = 89_000_000 + 1000 * ti + rep
    st0 = RD.MOD[ds].make("gas" if ds == "gas" else ("unsw" if ds == "unsw" else ds), target, seed, null); st, Lb = prefix_stream(st0, variant, seed); rows = []
    for delay in ((25,) if null else (0, 25, 100)):
        for budget in (0.05, 0.10):
            for name, (P, kw, eng) in RD.ARMS.items():
                r = run_monitor(st, P(**kw), budget, engine=eng, delay=delay, drain=True, record=True)
                k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum())
                al = r.alarm
                rows.append(dict(ds=ds, task=str(target), null=int(null), variant=variant, delay=delay, budget=budget, arm=name, rep=rep, Lb=Lb, alarm=-1 if al is None else al,
                                 pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb), rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget,
                                 exh_pre=int(r.t_exhaust is not None and r.t_exhaust < Lb), spent_frac=r.spent / r.budget, viol=int(r.spent > r.budget + 1e-9)))
        if rep == 0 and not null:  # reference: full feedback on the same prefixed stream
            r = run_monitor(st, FullFeedback(), 0.1, engine="sr", delay=delay, drain=True)
            rows.append(dict(ds=ds, task=str(target), null=0, variant=variant, delay=delay, budget=-1, arm="full_feedback@sr", rep=0, Lb=Lb, alarm=-1 if r.alarm is None else r.alarm,
                             pre_alarm=int(r.alarm is not None and r.alarm < Lb), nat_alarm=int(r.alarm is not None and r.alarm >= Lb), rem_at_prefix_end=np.nan, exh_pre=0, spent_frac=np.nan, viol=0))
    return rows
if __name__ == "__main__":
    T = RD.tasks()
    jobs = [(ds, t, i, rep, False, v) for ds, t, i in T for rep in range(50) for v in VARIANTS] + [(ds, t, i, rep, True, v) for ds, t, i in T for rep in range(20) for v in VARIANTS]
    import os
    out = sys.argv[1]; first = True; n = 0
    if os.path.exists(out) and os.path.getsize(out) > 0:  # resume: skip jobs whose rows are already on disk
        done = pd.read_csv(out, usecols=["ds", "task", "null", "variant", "rep"]).drop_duplicates()
        seen = set(zip(done.ds, done.task.astype(str), done.null, done.variant, done.rep)); first = False
        jobs = [j for j in jobs if (j[0], str(j[1]), int(j[4]), j[5], j[3]) not in seen]
    print(len(T), "tasks", len(jobs), "jobs to run", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs, chunksize=4)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 50 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
