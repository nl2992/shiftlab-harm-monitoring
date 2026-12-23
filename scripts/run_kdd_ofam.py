"""Protocol 16 (docs/kdd_outfamily_protocol.md). Usage: OUT.csv [workers]. Seeds 99,000,000 + 1000*cell + rep, 150 reps."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
ARMS = {"hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "de": ("de", dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": ("fres", dict(reserve_frac=0.5, release_frac=0.6))}
SCEN = ("benign_then_harm", "repeated_benign_then_harm", "benign_then_silent", "benign_burst", "harmful_burst", "stable_null")
CELLS = [dict(scenario=s, delay=d, budget=b) for s, d, b in itertools.product(SCEN, (60, 250, 500), (0.10, 0.20))]
BASE = 99_000_000; REPS = 150
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        spec = StreamSpec(c["scenario"], family="A", n=6000, n_val=1000, rho0=0.065, rho1=0.25, onset_frac=0.6, harm="strong")
        st = make_stream(spec, BASE + 1000 * i + rep, tariffs="heavy"); on = st.onset
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True, record=True); al = r.alarm
            k = min(on or 0, len(r.queried)); spent_on = float(st.price[:k][r.queried[:k]].sum()) if on else np.nan
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)),
                             alarm=-1 if al is None else al, exhausted=int(r.exhausted), rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - spent_on / r.budget,
                             viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, list(enumerate(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
