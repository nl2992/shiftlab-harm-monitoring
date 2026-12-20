"""T3 empirical check: detection vs pre-onset spending by onset time (validation seeds 71990000+). Usage: OUT.csv [reps]"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import StreamSpec, make_stream  # noqa
from shiftlab.kdd.monitor import DECuSumStyle, FixedGate, FixedReserve, FrontLoaded, PacedGate, V2TwoTimescale, run_monitor  # noqa

ARMS = {"fixed_gate@mix": (FixedGate, {}, "mix"), "paced@mix": (PacedGate, {}, "mix"), "front_loaded@mix": (FrontLoaded, {}, "mix"),
        "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr"),
        "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"),
        "v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr")}
CELLS = [(on, r) for on in (0.25, 0.5, 0.75) for r in (0.05, 0.10, 0.20)]


def work(a):
    ci, (on, r), reps = a
    rows = []
    for k in range(reps):
        st = make_stream(StreamSpec("harmful_burst", family="A", onset_frac=on, harm="strong"), 71_990_000 + 1000 * ci + k)
        for name, (P, kw, eng) in ARMS.items():
            res = run_monitor(st, P(**kw), r, record=True, engine=eng)
            before = int(res.queried[: st.onset].sum())
            det = res.alarm is not None and res.alarm >= st.onset
            rows.append(dict(onset_frac=on, budget=r, arm=name, labels_before_onset=before, nmax=res.budget, detected=int(det)))
    return rows


if __name__ == "__main__":
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    with Pool(9) as p:
        rows = [x for ch in p.imap_unordered(work, [(i, c, reps) for i, c in enumerate(CELLS)]) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
