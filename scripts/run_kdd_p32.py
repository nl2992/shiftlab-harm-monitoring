"""Protocol 32 (docs/kdd_protocol32.md). Usage: OUT.csv [workers] [pilot]. Seeds 102,000,000 + 1000*cell + rep, 400 reps (pilot: 1 cell, 3 reps, not analysed)."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DELinearPacePending, run_monitor
from shiftlab.kdd.stress import make_delays
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
ARMS = {"hpp": lambda: build(("delin", HPP)), "hpp_pending": lambda: DELinearPacePending(**HPP), "de": lambda: build(("de", dict(h=0.05, b=0.002, on_boost=1.5))), "fixed_reserve": lambda: build(("fres", dict(reserve_frac=0.5, release_frac=0.6)))}
DELAYS = (("constant", 25), ("constant", 100), ("geometric", 100), ("bursty", 100))
CELLS = [dict(family=f, budget=b, benign_len=L, mech=m, mean=d) for f, b, L, (m, d) in itertools.product("AC", (0.05, 0.10, 0.20), (0, 300, 600, 1000, 1600), DELAYS)]
BASE = 102_000_000; REPS = 400
def work(a):
    i, c, reps = a; rows = []
    for rep in range(reps):
        seed = BASE + 1000 * i + rep; spec = StreamSpec("regime_harm", family=c["family"], harm="strong", onset_frac=0.75, benign_len=c["benign_len"], duration=400)
        st = make_stream(spec, seed); on = st.onset; n = spec.n
        dl = make_delays(c["mech"], st, c["mean"], seed)
        b1 = max(0, on - 200); b0 = max(0, b1 - c["benign_len"]); B = c["budget"] * float(np.mean(st.val_price)) * n
        ratio = float((st.disagree[b0:b1] * st.price[b0:b1]).sum() / B)
        for nm, mk in ARMS.items():
            r = run_monitor(st, mk(), c["budget"], engine="sr", delays=dl, drain=True, order="prefix"); al = r.alarm
            rows.append(dict(**c, rep=rep, arm=nm, ratio=ratio, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    pilot = len(sys.argv) > 3 and sys.argv[3] == "pilot"
    jobs = [(0, CELLS[0], 3)] if pilot else [(i, c, REPS) for i, c in enumerate(CELLS)]
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs)):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"cell {k+1}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
