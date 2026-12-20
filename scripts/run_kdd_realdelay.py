"""Phase 5: imposed delay replay on frozen real streams (docs/kdd_realdelay_protocol.md). Usage: OUT.csv [workers]"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
import run_kdd_realdata as G, run_kdd_c5b as O, run_kdd_c4b as E
from shiftlab.kdd.monitor import DECuSumStyle, FixedReserve, FullFeedback, PacedGate, V2TwoTimescale, run_monitor
ARMS = {"v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr"),
        "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"), "de_cusum@sr": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5), "sr"),
        "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr"), "paced_gate@sr": (PacedGate, {}, "sr")}
MOD = {"gas": G, "unsw": G, "c5b": O, "eia": E}
def tasks():
    out = []; i = 0
    for ds, mod, par in (("gas", G, "gas_sensor"), ("unsw", G, "unsw"), ("c5b", O, "openml_c5b"), ("eia", E, "eia_forecast")):
        f = pd.read_parquet(ROOT / f"outputs/{par}/streams.parquet")
        for t in sorted(f.target.unique(), key=str): out.append((ds, t, i)); i += 1
    return out
def work(a):
    ds, target, ti, rep, null = a; seed = 85_000_000 + 1000 * ti + rep
    st = MOD[ds].make("gas" if ds == "gas" else ("unsw" if ds == "unsw" else ds), target, seed, null); rows = []
    for delay in ((25,) if null else (0, 25, 100)):
        for budget in (0.05, 0.10, 0.20):
            for name, (P, kw, eng) in ARMS.items():
                r = run_monitor(st, P(**kw), budget, engine=eng, delay=delay, drain=True)
                rows.append(dict(ds=ds, task=str(target), null=int(null), delay=delay, budget=budget, arm=name, rep=rep, alarm=r.alarm if r.alarm is not None else -1,
                                 spent=r.spent, budget_total=r.budget, exhausted=int(r.exhausted), pending=r.n_pending, viol=int(r.spent > r.budget + 1e-9)))
        if rep == 0 and not null:
            r = run_monitor(st, FullFeedback(), 0.1, engine="sr", delay=delay, drain=True)
            rows.append(dict(ds=ds, task=str(target), null=0, delay=delay, budget=-1, arm="full_feedback@sr", rep=0, alarm=r.alarm if r.alarm is not None else -1, spent=r.spent, budget_total=0, exhausted=0, pending=r.n_pending, viol=0))
    return rows
if __name__ == "__main__":
    T = tasks(); jobs = [(ds, t, i, rep, False) for ds, t, i in T for rep in range(50)] + [(ds, t, i, rep, True) for ds, t, i in T for rep in range(20)]
    print(len(T), "tasks", len(jobs), "jobs", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 9) as p: rows = [x for ch in p.imap_unordered(work, jobs, chunksize=1) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
