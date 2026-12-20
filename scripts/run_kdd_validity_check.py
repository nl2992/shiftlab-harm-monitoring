"""Empirical check of Theorem 1 (docs/kdd_theory.md): under the BOUNDARY null (E[cost|past]=eps) every arm's e-process
should have E[M_T] <= 1 and P(ever alarm) <= alpha. Seeds 72000000+ (calibration block). Usage: OUT.csv [paths]"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import StreamSpec, make_stream  # noqa
from shiftlab.kdd.monitor import (DECuSumStyle, FixedReserve, FrontLoaded, PacedGate, UniformHT, V1Reserve,
                                  V2TwoTimescale, V3EvidenceGrowth, run_monitor)  # noqa

ARMS = {"paced@mix": (PacedGate, {}, "mix"), "uniform_ht@mix": (UniformHT, {}, "mix"), "front_loaded@mix": (FrontLoaded, {}, "mix"),
        "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr"),
        "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"),
        "de_cusum@sr": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5), "sr"),
        "v1@sr": (V1Reserve, dict(f=0.2, kappa=2.0, use_evidence=True, fallback=1.0), "sr"),
        "v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr"),
        "v3@sr": (V3EvidenceGrowth, dict(delta=0.2, forecast="slow", kappa=2.0), "sr"),
        "paced@grapa": (PacedGate, {}, "grapa")}
CELLS = [(fam, sc, r) for fam in "AB" for sc in ("boundary_null", "boundary_burst") for r in (0.05, 0.2)]


def work(a):
    ci, (fam, sc, r), paths = a
    rows = []
    for k in range(paths):
        st = make_stream(StreamSpec(sc, family=fam, n=600, n_val=200), 72_000_000 + 10_000 * ci + k)
        for name, (P, kw, eng) in ARMS.items():
            res = run_monitor(st, P(**kw), r, stop_at_alarm=False, record=True, engine=eng)
            last = res.log_e[-1] if len(res.log_e) else 0.0
            rows.append(dict(family=fam, scenario=sc, budget=r, arm=name, E=float(np.exp(min(last, 50))), alarm=int(res.alarm is not None)))
    return rows


if __name__ == "__main__":
    paths = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    with Pool(9) as p:
        rows = [x for ch in p.imap_unordered(work, [(i, c, paths) for i, c in enumerate(CELLS)]) for x in ch]
    d = pd.DataFrame(rows)
    d.to_csv(sys.argv[1], index=False); print(len(d))
