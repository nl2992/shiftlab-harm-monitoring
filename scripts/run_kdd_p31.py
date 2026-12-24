"""Protocol 31 (docs/kdd_protocol31.md). Usage: OUT.csv [workers] [pilot]. Seeds 101,000,000 + 1000*cell + rep, 300 reps (pilot: 1 cell, 3 reps, not analysed)."""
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
SCEN = ("benign_then_harm", "harm_recover_harm", "harmful_burst", "benign_burst")
CELLS = [dict(family=f, scenario=s, mech=m, mean=d, budget=b, order=o) for f, s, m, d, b, o in itertools.product("AC", SCEN, ("geometric", "bursty", "tariff"), (25, 100), (0.10, 0.20), ("prefix", "reveal"))]
BASE = 101_000_000; REPS = 300
def work(a):
    i, c, reps = a; rows = []
    for rep in range(reps):
        seed = BASE + 1000 * i + rep; spec = StreamSpec(c["scenario"], family=c["family"], harm="strong"); st = make_stream(spec, seed); on = st.onset; dl = make_delays(c["mech"], st, c["mean"], seed)
        for nm, mk in ARMS.items():
            r = run_monitor(st, mk(), c["budget"], engine="sr", delays=dl, drain=True, order=c["order"]); al = r.alarm
            ep1 = int(al is not None and on is not None and on <= al < on + spec.duration) if c["scenario"] == "harm_recover_harm" else -1
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), ep1=ep1,
                             exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    pilot = len(sys.argv) > 3 and sys.argv[3] == "pilot"
    jobs = [(0, CELLS[0], 3)] if pilot else [(i, c, REPS) for i, c in enumerate(CELLS)]
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, jobs)):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"cell {k+1}/{len(jobs)} rows {n}", flush=True)
    print("DONE", n, flush=True)
