"""P0.4 sensitivity: legacy (pending dropped at exhaustion) vs drain (pending released). Usage: OUT.csv [workers]
Dev seeds 81,000,000+ (first block of tracker 2). Existing arms only."""
import sys
from multiprocessing import Pool
import pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_delay import ARMS
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
USE = ("v2@sr", "de_cusum@mix", "de_cusum@sr", "fixed_reserve@sr", "paced_gate@sr")
CELLS = [dict(family="A", scenario=s, delay=d, budget=r) for s in ("harmful_burst", "benign_burst") for d in (5, 25, 100) for r in (0.05, 0.10, 0.20)]
REPS = 200
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), 81_000_000 + 1000 * i + rep); on = st.onset
        for n in USE:
            ps, eng = ARMS[n]
            for drain in (False, True):
                r = run_monitor(st, build(ps), c["budget"], engine=eng, delay=c["delay"], drain=drain)
                assert r.n_requested == r.n_released + r.n_pending
                rows.append(dict(**c, rep=rep, arm=n, drain=int(drain), detected=int(r.alarm is not None and on is not None and r.alarm >= on),
                                 false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)), exhausted=int(r.exhausted),
                                 pending=r.n_pending, requested=r.n_requested, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 9) as p: rows = [x for ch in p.imap_unordered(work, list(enumerate(CELLS))) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
