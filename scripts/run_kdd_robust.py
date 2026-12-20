"""Protocol 12. Usage: misspec|calib OUT.csv [workers]."""
import sys
from multiprocessing import Pool
import pandas as pd
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, run_monitor
from shiftlab.kdd.stress import make_delays
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
MCELLS = [(sc, d, r) for sc in ("benign_then_harm", "benign_burst") for d in (25, 100) for r in (0.5, 0.75, 1.0, 1.5, 2.0)]
def wm(i):
    sc, d, r = MCELLS[i]; rows = []
    for rep in range(200):
        st = make_stream(StreamSpec(sc, family="A", harm="strong"), 97_000_000 + 1000 * i + rep); on = st.onset
        for nm, pol in (("hpp", DELinearPace(n_hat_ratio=r, **HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, drain=True); al = x.alarm
            rows.append(dict(scenario=sc, delay=d, ratio=r, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return rows
CONFIGS = ([("C", m, r) for m in ("constant", "geometric", "bursty", "tariff", "outcome") for r in (0.10, 0.20)] + [("B", "constant", 0.10), ("B", "constant", 0.20), ("A", "geometric", 0.20), ("A", "outcome", 0.20)])
PATHS, CHUNK = 2000, 250
def wc(a):
    ci, start = a; fam, mech, r = CONFIGS[ci]; rows = []
    for k in range(start, start + CHUNK):
        st = make_stream(StreamSpec("boundary_burst", family=fam), 97_500_000 + 40_000 * ci + k); dl = make_delays(mech, st, 25, 97_500_000 + 40_000 * ci + k)
        for order in ("reveal", "prefix"):
            x = run_monitor(st, DELinearPace(**HPP), r, engine="sr", delays=dl, drain=True, order=order)
            rows.append(dict(config=ci, family=fam, mech=mech, r=r, order=order, path=k, alarm=int(x.alarm is not None), exhausted=int(x.exhausted), violation=int(x.spent > x.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode = sys.argv[1]; jobs = list(range(len(MCELLS))) if mode == "misspec" else [(ci, s) for ci in range(len(CONFIGS)) for s in range(0, PATHS, CHUNK)]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as p: rows = [x for ch in p.imap_unordered(wm if mode == "misspec" else wc, jobs) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print("DONE", len(rows))
