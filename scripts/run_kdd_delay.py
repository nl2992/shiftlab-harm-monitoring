"""Confirmatory delay test (docs/kdd_delay_protocol.md). Usage: OUT.csv [workers]"""
import sys
from multiprocessing import Pool
import pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
ARMS = {"v2@sr": (("v2", dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)), "sr"), "de_cusum@mix": (("de", dict(h=0.05, b=0.001, on_boost=1.5)), "mix"),
        "de_cusum@sr": (("de", dict(h=0.05, b=0.002, on_boost=1.5)), "sr"), "fixed_reserve@sr": (("fres", dict(reserve_frac=0.5, release_frac=0.6)), "sr"),
        "paced_gate@sr": (("paced", {}), "sr"), "full_feedback@mix": (("ff", {}), "mix")}
CELLS = [dict(family=f, scenario=s, delay=d, budget=r) for f in "AB" for s in ("harmful_burst", "benign_burst", "transient_harmful_burst") for d in (0, 5, 25, 100) for r in (0.05, 0.10, 0.20)]
REPS = 300
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), 80_000_000 + 1000 * i + rep); on = st.onset
        for n, (ps, eng) in ARMS.items():
            r = run_monitor(st, build(ps), c["budget"], engine=eng, delay=c["delay"])
            rows.append(dict(**c, rep=rep, arm=n, detected=int(r.alarm is not None and on is not None and r.alarm >= on), false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)),
                             exhausted=int(r.exhausted), viol=int(n != "full_feedback@mix" and r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 9) as p: rows = [x for ch in p.imap_unordered(work, list(enumerate(CELLS))) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
