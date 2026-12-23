"""Protocol 22 (docs/kdd_horizon_protocol.md). Usage: OUT.csv [workers]."""
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DoublingHorizonHPP, run_monitor
from shiftlab.kdd.stress import make_delays
H = dict(h=0.03, b=0.002, on_boost=1.0)
MECHS = ("constant25", "constant100", "geometric25", "bursty25"); CELLS = [(sc, m) for sc in ("benign_then_harm", "benign_burst") for m in MECHS]
def work(i):
    sc, m = CELLS[i]; rows = []
    for rep in range(200):
        seed = 99_860_000 + 1000 * i + rep; st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed); on = st.onset
        dl, d = (None, int(m[8:])) if m.startswith("constant") else (make_delays(m[:-2], st, 25, seed), 0)
        for nm, pol in (("hpp_doubling", DoublingHorizonHPP(**H)), ("hpp", DELinearPace(**H)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, delays=dl, drain=True, record=True); al = x.alarm
            k = min(on or 0, len(x.queried)); sp = float(st.price[:k][x.queried[:k]].sum()) if on else np.nan
            rows.append(dict(scenario=sc, mech=m, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted),
                             rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - sp / x.budget, viol=int(x.spent > x.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        for k, ch in enumerate(p.imap_unordered(work, range(len(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch); print(f"cell {k+1}/{len(CELLS)}", flush=True)
    print("DONE", n, flush=True)
