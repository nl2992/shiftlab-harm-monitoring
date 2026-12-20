"""Theorem 4(i) check: rationed pacing keeps E[R_t] >= B (n-t+1)/n iff the demand bound holds. Calibration-block seeds 72500000+. Usage OUT.csv [paths]"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import StreamSpec, make_stream  # noqa
from shiftlab.kdd.monitor import Ration, run_monitor  # noqa

CASES = [("stable_null", 0.5, "holds"), ("stable_null", 0.1, "holds"), ("benign_burst", 0.5, "holds"), ("benign_burst", 0.1, "violated")]
T = (600, 1200, 1800, 2300)


def work(a):
    ci, (sc, dmax, tag), paths = a
    rows = []
    for k in range(paths):
        st = make_stream(StreamSpec(sc, family="A"), 72_500_000 + 10_000 * ci + k)
        r = run_monitor(st, Ration(dmax), 0.1, stop_at_alarm=False, record=True, engine="mix")
        spent = np.cumsum(r.queried * st.price[: len(r.queried)])
        for t in T:
            sp = spent[min(t, len(spent)) - 1] if len(spent) else 0.0
            rows.append(dict(scenario=sc, dmax=dmax, assumption=tag, t=t, remaining=r.budget - sp, plan=r.budget * (len(st.price) - t + 1) / len(st.price), exhausted=int(r.exhausted)))
    return rows


if __name__ == "__main__":
    paths = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    with Pool(9) as p:
        rows = [x for ch in p.imap_unordered(work, [(i, c, paths) for i, c in enumerate(CASES)]) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
