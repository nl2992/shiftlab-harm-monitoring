"""Run the KDD dev benchmark (docs/kdd_dev_benchmark_protocol.md). Usage: run_kdd_benchmark.py OUT.csv [reps]"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import EPS, SCENARIOS, StreamSpec, make_stream  # noqa: E402
from shiftlab.kdd.monitor import make_arm, run_monitor  # noqa: E402

ARMS = ["uniform_ht", "fixed_gate", "paced_gate", "front_loaded", "uniform_temporal", "fixed_reserve",
        "de_cusum_style", "fixed_gate@grapa", "paced_gate@grapa", "fixed_gate@sr", "paced_gate@sr", "full_feedback"]
BASE_SEED = 70_000_000


def cells():
    out = []
    for fam in "AB":
        for sc in SCENARIOS:
            for r in (0.05, 0.10, 0.20):
                out.append(dict(family=fam, scenario=sc, budget=r, rho1=0.41, onset_frac=0.5, harm="moderate", sweep="main"))
    for onset in (0.25, 0.75):
        out.append(dict(family="A", scenario="harmful_burst", budget=0.10, rho1=0.41, onset_frac=onset, harm="moderate", sweep="onset"))
    for rho1 in (0.12, 0.25, 0.60):
        out.append(dict(family="A", scenario="harmful_burst", budget=0.10, rho1=rho1, onset_frac=0.5, harm="moderate", sweep="rho1"))
    for harm in ("weak", "strong"):
        out.append(dict(family="A", scenario="harmful_burst", budget=0.10, rho1=0.41, onset_frac=0.5, harm=harm, sweep="harm"))
    return out


def work(args):
    idx, cell, reps = args
    rows = []
    for rep in range(reps):
        spec = StreamSpec(cell["scenario"], family=cell["family"], rho1=cell["rho1"], onset_frac=cell["onset_frac"], harm=cell["harm"])
        st = make_stream(spec, BASE_SEED + 1000 * idx + rep)
        harm_cum = np.concatenate([[0.0], np.cumsum(np.maximum(st.excess - EPS, 0))])
        for arm in ARMS:
            pol, eng = make_arm(arm)
            r = run_monitor(st, pol, cell["budget"], engine=eng)
            onset = st.onset
            fa = r.alarm is not None and (onset is None or r.alarm < onset)
            det = r.alarm is not None and onset is not None and r.alarm >= onset
            end = r.alarm + 1 if r.alarm is not None else spec.n
            rows.append(dict(cell=idx, **cell, rep=rep, arm=arm, onset=onset, alarm=r.alarm, detected=int(det),
                             false_alarm=int(fa), delay=(r.alarm - onset if det else (spec.n - onset if onset is not None else np.nan)),
                             exhausted=int(r.exhausted), coverage=(r.stop / spec.n if r.exhausted else 1.0),
                             spent=r.spent, budget_total=r.budget, excess_harm=float(harm_cum[min(end, spec.n)])))
    return rows


if __name__ == "__main__":
    out = Path(sys.argv[1]); reps = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    jobs = [(i, c, reps) for i, c in enumerate(cells())]
    with Pool(9) as p:
        res = [row for chunk in p.imap_unordered(work, jobs) for row in chunk]
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(res).to_csv(out, index=False)
    print("rows", len(res))
