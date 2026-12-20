"""Protocol 10 (docs/kdd_regime_protocol.md). Usage: OUT.csv [workers]. Seeds 95,000,000 + 1000*cell + rep."""
import itertools, math, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
ARMS = {"de": ("de", dict(h=0.05, b=0.002, on_boost=1.5)), "hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "hpp_accel": ("delina", dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0)), "fixed_reserve": ("fres", dict(reserve_frac=0.5, release_frac=0.6))}
CELLS = [dict(budget=b, demand=dm, duration=du, delay=d) for b, dm, du, d in itertools.product((0.025, 0.05, 0.10, 0.20), (0, 0.25, 0.5, 1, 2), (120, 240, 600, 1200), (25, 100))]
BASE = 95_000_000; REPS = 40
def work(a):
    i, c = a; rows = []; bl = 0 if c["demand"] == 0 else min(math.ceil(c["demand"] * c["budget"] * 2400 / 0.41), 1000)
    for rep in range(REPS):
        spec = StreamSpec("regime_harm", family="A", harm="strong", onset_frac=0.5, benign_len=bl, duration=c["duration"]); st = make_stream(spec, BASE + 1000 * i + rep); on = st.onset; n = spec.n
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True, record=True); al = r.alarm; det = al is not None and al >= on; k = min(on, len(r.queried)); spent_on = float(st.price[:k][r.queried[:k]].sum())
            rows.append(dict(**c, benign_len=bl, rep=rep, arm=nm, detected=int(det), pre_alarm=int(al is not None and al < on), alarm=-1 if al is None else al, in_window=int(det and al < on + c["duration"] + c["delay"]), exh_pre=int(r.t_exhaust is not None and r.t_exhaust < on),
                             exhausted=int(r.exhausted), rem_at_onset=np.nan if (al is not None and al < on) else 1 - spent_on / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 3) as p:
        for k, ch in enumerate(p.imap_unordered(work, list(enumerate(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            if k % 10 == 0: print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
