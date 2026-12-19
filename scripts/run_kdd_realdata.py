"""C5: frozen KDD panel on Gas Sensor and UNSW real streams (docs/kdd_realdata_protocol.md). Usage: OUT.csv"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from shiftlab.kdd.burst import Stream, StreamSpec  # noqa
from shiftlab.kdd.monitor import DECuSumStyle, FixedReserve, FullFeedback, PacedGate, UniformHT, V2TwoTimescale, run_monitor  # noqa

ARMS = {"v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr"),
        "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"),
        "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr"),
        "paced_gate@sr": (PacedGate, {}, "sr"), "paced_gate@mix": (PacedGate, {}, "mix"), "uniform_ht@mix": (UniformHT, {}, "mix")}
WARM = 200
_c = {}


def frame(ds):
    if ds not in _c:
        _c[ds] = pd.read_parquet(ROOT / f"outputs/{'gas_sensor' if ds == 'gas' else 'unsw'}/streams.parquet")
    return _c[ds]


def make(ds, target, seed, null):
    f = frame(ds); f = f[f.target == target].sort_values("index")
    a = f.disagreement.to_numpy(bool); z = f.paired_cost.to_numpy(float)
    if null:
        z = z * np.where(np.random.default_rng([seed, 1]).random(len(z)) < 0.5, -1.0, 1.0)
    n = len(z) - WARM
    spec = StreamSpec("stable_null", family="A", n=n, n_val=WARM)
    return Stream(spec, a[WARM:], z[WARM:], np.ones(n), np.random.default_rng(seed).random(n), a[:WARM], np.ones(WARM), np.zeros(n), np.zeros(n), None)


def work(t):
    ds, target, ti, rep, null = t; seed = 74_000_000 + 1000 * ti + rep
    st = make(ds, target, seed, null); rows = []
    for budget in (0.05, 0.10, 0.20):
        for name, (P, kw, eng) in ARMS.items():
            r = run_monitor(st, P(**kw), budget, engine=eng)
            rows.append(dict(ds=ds, task=target, null=int(null), budget=budget, arm=name, rep=rep, alarm=r.alarm if r.alarm is not None else -1,
                             spent=r.spent, budget_total=r.budget, exhausted=int(r.exhausted)))
    if rep == 0 and not null:
        r = run_monitor(st, FullFeedback(), 0.1, engine="mix")
        rows.append(dict(ds=ds, task=target, null=0, budget=-1, arm="full_feedback@mix", rep=0, alarm=r.alarm if r.alarm is not None else -1, spent=r.spent, budget_total=0, exhausted=0))
    return rows


if __name__ == "__main__":
    gas = [("gas", t, i) for i, t in enumerate(range(1, 7))]
    uns = [("unsw", t, 10 + i) for i, t in enumerate(["any", "DoS", "Exploits", "Fuzzers", "Generic"])]
    jobs = [(ds, t, ti, rep, False) for ds, t, ti in gas for rep in range(100)] + [(ds, t, ti, rep, False) for ds, t, ti in uns for rep in range(30)] \
        + [(ds, t, ti, rep, True) for ds, t, ti in gas for rep in range(50)]
    with Pool(9) as p:
        rows = [x for ch in p.imap_unordered(work, jobs, chunksize=2) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
