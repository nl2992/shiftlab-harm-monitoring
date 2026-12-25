"""Protocol 34 (docs/kdd_protocol34.md). Usage: dev|held|real OUT.csv [workers] [pilot].
dev: seeds 104,000,000 + 1000*cell + rep, 100 reps. held: seeds 105,000,000 + ..., 250 reps. real: seeds 106,000,000 + 1000*task + rep, 20 reps (P33 tasks)."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
from shiftlab.kdd.stress import make_delays
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
RES = [(f, r) for f in (0.3, 0.5, 0.7) for r in (0.4, 0.5, 0.6, 0.7, 0.8)]
def arms():
    a = {"hpp": lambda: build(("delin", HPP)), "de": lambda: build(("de", dict(h=0.05, b=0.002, on_boost=1.5)))}
    for f, r in RES: a[f"res|{f}|{r}"] = (lambda f=f, r=r: build(("fres", dict(reserve_frac=f, release_frac=r))))
    return a
DELAYS = (("constant", 25), ("constant", 100), ("geometric", 100))
CELLS = [dict(family=f, onset_frac=o, benign_len=L, budget=b, mech=m, mean=d) for f, o, L, b, (m, d) in itertools.product("AC", (0.50, 0.75, 0.90), (0, 600, 1000), (0.05, 0.10, 0.20), DELAYS)]
def work(a):
    mode, i, c, reps, base = a; rows = []; AR = arms()
    for rep in range(reps):
        seed = base + 1000 * i + rep; spec = StreamSpec("regime_harm", family=c["family"], harm="strong", onset_frac=c["onset_frac"], benign_len=c["benign_len"], duration=400)
        st = make_stream(spec, seed); on = st.onset; n = spec.n; dl = make_delays(c["mech"], st, c["mean"], seed)
        for nm, mk in AR.items():
            r = run_monitor(st, mk(), c["budget"], engine="sr", delays=dl, drain=True, order="prefix"); al = r.alarm
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
def work_real(a):
    import run_kdd_p33 as P33
    ds, t, ti, rep = a; seed = 106_000_000 + 1000 * ti + rep; st0 = P33.base_stream(ds, t, seed); rows = []; AR = arms()
    for b, m in ((0.05, 2), (0.05, 4), (0.10, 1), (0.10, 2), (0.20, 1)):
        st, Lb = P33.prefixed(st0, seed, b, m)
        for delay in (25, 100):
            for nm, mk in AR.items():
                r = run_monitor(st, mk(), b, engine="sr", delay=delay, drain=True); al = r.alarm
                rows.append(dict(src=ds, task=str(t), budget=b, m=m, delay=delay, arm=nm, rep=rep, nat_alarm=int(al is not None and al >= Lb), pre_alarm=int(al is not None and al < Lb), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 6; pilot = len(sys.argv) > 4 and sys.argv[4] == "pilot"
    if mode == "real":
        import run_kdd_p33 as P33
        T = P33.task_list(); jobs = [(T[0][0], T[0][1], T[0][2], 0)] if pilot else [(ds, t, i, rep) for ds, t, i in T for rep in range(20)]; fn = work_real
    else:
        reps, base = (100, 104_000_000) if mode == "dev" else (250, 105_000_000)
        jobs = [(mode, 0, CELLS[0], 2, base)] if pilot else [(mode, i, c, reps, base) for i, c in enumerate(CELLS)]; fn = work
    print(len(jobs), "jobs", flush=True); first = True; n = 0
    with Pool(w) as p:
        for k, ch in enumerate(p.imap_unordered(fn, jobs)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"job {k+1}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
