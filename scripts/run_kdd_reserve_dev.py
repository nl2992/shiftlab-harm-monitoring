"""Protocol 9 development runner (docs/kdd_protected_accel_protocol.md). Usage: synth|real OUT.csv [workers]."""
import itertools, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_realdelay as RD
import run_kdd_realprefix2 as RP
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
GRID = {f"res_t{t}_m{m}": ("delinar", dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=t, mult=float(m), reserve_frac=0.5)) for t, m in itertools.product((0.003, 0.01), (2, 4))}
ARMS = {"hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum": ("de", dict(h=0.05, b=0.002, on_boost=1.5)), "acc_w300_t0.003_m4": ("delina", dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0)), **GRID}
def synth_cells():
    c = []
    for fam in ("A", "C"):
        for sc in ("benign_then_harm", "repeated_benign_then_harm", "harmful_burst", "benign_burst"):
            c += [dict(scenario=sc, onset=o, delay=d, budget=0.10, family=fam) for o in (0.5, 0.75) for d in (25, 100)]
        c += [dict(scenario="stable_null", onset=0.5, delay=d, budget=0.10, family=fam) for d in (25, 100)]
    return c
REPS = {"A": 60, "C": 40}
def work_synth(a):
    i, c = a; rows = []
    for rep in range(REPS[c["family"]]):
        spec = StreamSpec(c["scenario"], family=c["family"], harm="strong", onset_frac=c["onset"]); st = make_stream(spec, 93_000_000 + 1000 * i + rep); on = st.onset; n = spec.n
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True, record=True); al = r.alarm
            det = al is not None and on is not None and al >= on; k = min(on or 0, len(r.queried)); spent_on = float(st.price[:k][r.queried[:k]].sum()) if on else np.nan
            row = dict(**c, rep=rep, arm=nm, detected=int(det), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), spent_frac=r.spent / r.budget,
                       rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - spent_on / r.budget, viol=int(r.spent > r.budget + 1e-9))
            rows.append(row)
    return rows
def work_real(a):
    ds, target, ti, rep, null = a; seed = 93_500_000 + 1000 * ti + rep; rows = []
    st0 = RD.MOD[ds].make("gas" if ds == "gas" else ("unsw" if ds == "unsw" else ds), target, seed, null); st, Lb = RP.prefix_stream(st0, seed)
    for budget in (0.05, 0.10):
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), budget, engine="sr", delay=25, drain=True, record=True); k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum()); al = r.alarm
            rows.append(dict(ds=ds, task=str(target), null=int(null), budget=budget, arm=nm, rep=rep, Lb=Lb, alarm=-1 if al is None else al, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                             rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget, spent_frac=r.spent / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; nw = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    if mode == "synth": jobs, fn = list(enumerate(synth_cells())), work_synth
    else:
        T = RD.tasks(); jobs = [(ds, t, i, rep, False) for ds, t, i in T for rep in range(12)] + [(ds, t, i, rep, True) for ds, t, i in T for rep in range(6)]; fn = work_real
    first = True; n = 0
    with Pool(nw) as p:
        for k, ch in enumerate(p.imap_unordered(fn, jobs)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 20 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
