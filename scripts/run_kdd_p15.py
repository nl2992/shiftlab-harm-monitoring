"""Protocol 15 (docs/kdd_realworld_protocol.md). Usage: chron|prefix OUT.csv [workers]. 32 tasks, seeds 98,800,000 + 1000*task_index + rep.
chron: natural-order stream, delays 0/25/100, budgets 5/10/20%, arms hpp, de_cusum@sr, fixed_reserve@sr (+ full_feedback@sr once per task and delay), 50 natural + 20 sign-flipped null reps.
prefix: budget-scaled benign prefix before the natural stream (as protocols 5/8), delays 25/100, budgets 5/10%, 40 natural + 20 null reps."""
import os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
import run_kdd_realdelay as RD
import run_kdd_accel_real as AR
from shiftlab.kdd.burst import Stream, StreamSpec
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, FixedReserve, FullFeedback, run_monitor
WARM = 200; BASE = 98_800_000
ARMS = {"hpp@sr": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum@sr": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6))}
FAM = {"gas": "F1 sensor", "eeg": "F1 sensor", "unsw": "F2 network", "kdd99": "F2 network", "electricity": "F3 energy", "eia": "F3 energy", "airlines": "F4 transport/ecology", "covertype": "F4 transport/ecology", "bank": "F5 finance", "creditcard": "F5 finance"}
_f = {}
def p15_frame():
    if "f" not in _f: _f["f"] = pd.read_parquet(ROOT / "outputs/openml_p15/streams.parquet")
    return _f["f"]
def make_p15(target, seed, null):
    f = p15_frame(); f = f[f.target == target].sort_values("index"); a = f.disagreement.to_numpy(bool); z = f.paired_cost.to_numpy(float)
    if null: z = z * np.where(np.random.default_rng([seed, 1]).random(len(z)) < 0.5, -1.0, 1.0)
    n = len(z) - WARM; spec = StreamSpec("stable_null", family="A", n=n, n_val=WARM)
    return Stream(spec, a[WARM:], z[WARM:], np.ones(n), np.random.default_rng(seed).random(n), a[:WARM], np.ones(WARM), np.zeros(n), np.zeros(n), None)
def tasks():
    T = list(RD.tasks()); out = [(ds, t) for ds, t, _ in T]
    out += [("p15", t) for t in sorted(p15_frame().target.unique(), key=lambda s: list(p15_frame().target.unique()).index(s))]
    return [(ds, t, i) for i, (ds, t) in enumerate(out)]
def dsname(ds, t): return str(t).split(":")[0] if ds in ("c5b", "p15") else ds
def stream(ds, t, seed, null): return make_p15(t, seed, null) if ds == "p15" else RD.MOD[ds].make("gas" if ds == "gas" else ("unsw" if ds == "unsw" else ds), t, seed, null)
def work(a):
    mode, ds, t, ti, rep, null = a; seed = BASE + 1000 * ti + rep; rows = []; fam = FAM[dsname(ds, t)]
    st0 = stream(ds, t, seed, null)
    if mode == "chron":
        st, Lb = st0, 0; delays, budgets = ((25,) if null else (0, 25, 100)), (0.05, 0.10, 0.20)
    else:
        st, Lb = AR.prefix_stream(st0, seed); delays, budgets = ((25,) if null else (25, 100)), (0.05, 0.10)
    for delay in delays:
        for budget in budgets:
            for name, (P, kw) in ARMS.items():
                r = run_monitor(st, P(**kw), budget, engine="sr", delay=delay, drain=True, record=(mode == "prefix")); al = r.alarm
                row = dict(family=fam, ds=ds, task=str(t), null=int(null), delay=delay, budget=budget, arm=name, rep=rep, Lb=Lb, n_nat=st0.spec.n, alarm=-1 if al is None else al, pre_alarm=int(al is not None and al < Lb),
                           nat_alarm=int(al is not None and al >= Lb), exhausted=int(r.exhausted), spent_frac=r.spent / r.budget, viol=int(r.spent > r.budget + 1e-9))
                if mode == "prefix":
                    k = min(Lb, len(r.queried)); spent_pre = float(st.price[:k][r.queried[:k]].sum()); row["rem_at_prefix_end"] = np.nan if (al is not None and al < Lb) else 1 - spent_pre / r.budget
                    row["exh_pre"] = int(r.t_exhaust is not None and r.t_exhaust < Lb)
                rows.append(row)
        if mode == "chron" and rep == 0 and not null:
            r = run_monitor(st, FullFeedback(), 0.1, engine="sr", delay=delay, drain=True)
            rows.append(dict(family=fam, ds=ds, task=str(t), null=0, delay=delay, budget=-1, arm="full_feedback@sr", rep=0, Lb=0, n_nat=st0.spec.n, alarm=-1 if r.alarm is None else r.alarm, pre_alarm=0, nat_alarm=int(r.alarm is not None), exhausted=0, spent_frac=0, viol=0))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; T = tasks(); nat, nul = (50, 20) if mode == "chron" else (40, 20)
    jobs = [(mode, ds, t, i, rep, False) for ds, t, i in T for rep in range(nat)] + [(mode, ds, t, i, rep, True) for ds, t, i in T for rep in range(nul)]
    first = True
    if os.path.exists(out) and os.path.getsize(out) > 0:
        d = pd.read_csv(out, usecols=["ds", "task", "null", "rep"]).drop_duplicates(); seen = set(zip(d.ds, d.task.astype(str), d["null"], d.rep)); first = False
        jobs = [j for j in jobs if (j[1], str(j[2]), int(j[5]), j[4]) not in seen]
    print(len(T), "tasks", len(jobs), "jobs", flush=True); n = 0
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 100 == 0: print(f"job {k}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
