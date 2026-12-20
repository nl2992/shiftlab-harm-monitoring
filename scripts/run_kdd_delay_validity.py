"""Phase 4 calibration (docs/kdd_delay_validity_protocol.md). Usage: OUT.csv [workers]"""
import sys
from multiprocessing import Pool
import pandas as pd
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, PacedGate, V2TwoTimescale, run_monitor
from shiftlab.kdd.stress import make_delays
ARMS = {"v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr"),
        "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"), "paced_gate@sr": (PacedGate, {}, "sr")}
CONFIGS = ([("C", m, r) for m in ("constant", "geometric", "bursty", "tariff", "outcome") for r in (0.10, 0.20)]
           + [("B", "constant", 0.10), ("B", "constant", 0.20), ("A", "geometric", 0.20), ("A", "outcome", 0.20)])
PATHS, CHUNK = 5000, 250
def work(a):
    ci, start = a; fam, mech, r = CONFIGS[ci]; rows = []
    for k in range(start, start + CHUNK):
        st = make_stream(StreamSpec("boundary_burst", family=fam), 84_000_000 + 40_000 * ci + k)
        dl = make_delays(mech, st, 25, 84_000_000 + 40_000 * ci + k)
        for name, (P, kw, eng) in ARMS.items():
            x = run_monitor(st, P(**kw), r, engine=eng, delays=dl, drain=True)
            rows.append(dict(config=ci, family=fam, mech=mech, r=r, arm=name, path=k, alarm=int(x.alarm is not None), exhausted=int(x.exhausted), violation=int(x.spent > x.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    jobs = [(ci, s) for ci in range(len(CONFIGS)) for s in range(0, PATHS, CHUNK)]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 9) as p: rows = [x for ch in p.imap_unordered(work, jobs) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
