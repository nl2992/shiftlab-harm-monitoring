"""Non-inferiority confirmation (docs/kdd_noninf_protocol.md). Usage: OUT.csv [workers]. Seeds 86,000,000+."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_ablate as ab
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
KEEP = ["de", "v2", "de_pa", "v2_nopause", "full_feedback"]
A = [dict(c, family="A") for c in ab.CONF]
C = ([dict(scenario="harmful_burst", harm=h, onset=o, delay=d, budget=r, family="C") for h in ("moderate", "strong") for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
     + [dict(scenario="benign_burst", harm="strong", onset=o, delay=d, budget=r, family="C") for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
     + [dict(scenario="stable_null", harm="strong", onset=0.5, delay=d, budget=r, family="C") for d in (0, 25, 100, 200) for r in (0.10, 0.20)])
CELLS = A + C; BASE = 86_000_000; REPS = 400
def work(a):
    i, c = a; rows = []
    for rep in range(REPS):
        spec = StreamSpec(c["scenario"], family=c["family"], harm=c["harm"], onset_frac=c.get("onset", 0.5))
        st = make_stream(spec, BASE + 1000 * i + rep); on = st.onset
        for n in KEEP:
            kind, ps = ab.ARMS[n]
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True)
            det = r.alarm is not None and on is not None and r.alarm >= on
            rows.append(dict(**c, rep=rep, arm=n, detected=int(det), false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)),
                             exhausted=int(r.exhausted), spent_frac=r.spent / r.budget, viol=int(n != "full_feedback" and r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    out = sys.argv[1]; first = True; n = 0
    todo = list(enumerate(CELLS))
    if os.path.exists(out):  # resume: skip cells already complete in OUT (REPS x arms rows); each cell is appended as one chunk
        d = pd.read_csv(out); key = ["scenario", "harm", "onset", "delay", "budget", "family"]
        done = {tuple(k) for k, g in d.groupby(key) if len(g) == REPS * len(KEEP)}
        todo = [(i, c) for i, c in todo if tuple(c[k] for k in key) not in done]; first = False; n = len(d)
        print(f"resume: {len(CELLS) - len(todo)} cells done, {len(todo)} to run", flush=True)
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, todo)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
