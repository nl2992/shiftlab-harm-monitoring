"""Protocol 18 (docs/kdd_randdelay_protocol.md). Usage: OUT.csv [workers]. Seeds 99,100,000 + 1000*cell + rep, 100 reps."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
from shiftlab.kdd.stress import make_delays
ARMS = {"hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "de": ("de", dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": ("fres", dict(reserve_frac=0.5, release_frac=0.6))}
SCEN = ("benign_then_harm", "harm_recover_harm", "harmful_burst", "benign_burst")
CELLS = [dict(family=f, scenario=s, mech=m, mean=d, budget=b, order=o) for f, s, m, d, b, o in itertools.product("AC", SCEN, ("geometric", "bursty", "tariff"), (25, 100), (0.10, 0.20), ("prefix", "reveal"))]
BASE = 99_100_000; REPS = 100
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        seed = BASE + 1000 * i + rep; spec = StreamSpec(c["scenario"], family=c["family"], harm="strong"); st = make_stream(spec, seed); on = st.onset; dl = make_delays(c["mech"], st, c["mean"], seed)
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delays=dl, drain=True, order=c["order"]); al = r.alarm
            ep1 = int(al is not None and on is not None and on <= al < on + spec.duration) if c["scenario"] == "harm_recover_harm" else -1
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), ep1=ep1,
                             exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, list(enumerate(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
