"""Protocol 20 (docs/kdd_hppablate_protocol.md). Usage: OUT.csv [workers]. Seeds 99,800,000 + 1000*cell + rep, 100 reps."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DELinearPace, HorizonPacingOnly, DECuSumStyle, run_monitor
from shiftlab.kdd.stress import make_delays
H = dict(h=0.03, b=0.002, on_boost=1.0)
ARMS = {"hpp": lambda: DELinearPace(**H), "no_pause": lambda: HorizonPacingOnly(on_boost=1.0), "fixed_demand": lambda: DELinearPace(fixed_demand=True, **H), "no_floor": lambda: DELinearPace(q_floor=0.0, **H), "de": lambda: DECuSumStyle(h=0.05, b=0.002, on_boost=1.5)}
DELAYS = [("constant", 25, "prefix"), ("constant", 100, "prefix"), ("geometric", 25, "prefix"), ("tariff", 25, "prefix")]
CELLS = [dict(family=f, scenario=s, mech=m, mean=d, order=o, budget=b) for f, s, (m, d, o), b in itertools.product("AC", ("benign_then_harm", "benign_burst", "harmful_burst"), DELAYS, (0.10, 0.20))]
BASE = 99_800_000; REPS = 100
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        seed = BASE + 1000 * i + rep; st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), seed); on = st.onset; dl = make_delays(c["mech"], st, c["mean"], seed)
        for nm, mk in ARMS.items():
            r = run_monitor(st, mk(), c["budget"], engine="sr", delays=dl, drain=True, order=c["order"]); al = r.alarm
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, list(enumerate(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
