"""Phase 2 mechanism ablation (tracker 2). Usage: MODE OUT.csv [workers]   MODE in screen|confirm
screen: development seeds 82,000,000+, 100 reps/cell, representative cells. confirm is added only after the panel is frozen."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
V2 = dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)
DE = dict(h=0.05, b=0.002, on_boost=1.5)
ARMS = {  # all primary arms on the SR engine
    "de": ("de", DE), "de_pa": ("de", dict(DE, pending_aware=True)),
    "v2": ("v2", V2), "v2_noburst": ("v2", dict(V2, kappa=1e9)), "v2_nopause": ("v2", dict(V2, pause=False)), "v2_pa": ("v2", dict(V2, pending_aware=True)),
    "fixed_reserve": ("fres", dict(reserve_frac=0.5, release_frac=0.6)), "paced_gate": ("paced", {}), "full_feedback": ("ff", {}),
}
SCREEN = [dict(scenario=s, harm=h, delay=d, budget=r) for s in ("harmful_burst", "benign_burst", "transient_harmful_burst", "recurring_bursts", "gradual_deterioration")
          for h in ("moderate", "strong") for d in (0, 25, 100, 200) for r in (0.05, 0.10, 0.20)]
CONF = ([dict(scenario="harmful_burst", harm=h, onset=o, delay=d, budget=r) for h in ("moderate", "strong") for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
        + [dict(scenario="transient_harmful_burst", harm="strong", onset=0.5, delay=d, budget=r) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
        + [dict(scenario="benign_burst", harm="strong", onset=o, delay=d, budget=r) for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.05, 0.10, 0.20)]
        + [dict(scenario="stable_null", harm="strong", onset=0.5, delay=d, budget=r) for d in (0, 25, 100, 200) for r in (0.05, 0.10, 0.20)])
MODES = {"screen": (SCREEN, 82_000_000, 100), "confirm": (CONF, 83_000_000, 400)}
def work(a):
    i, c, base, reps = a; rows = []
    drain = os.environ.get("DRAIN", "1") == "1"
    for rep in range(reps):
        spec = StreamSpec(c["scenario"], family=c.get("family", "A"), harm=c["harm"], onset_frac=c.get("onset", 0.5))
        st = make_stream(spec, base + 1000 * i + rep); on = st.onset
        for n, ps in ARMS.items():
            r = run_monitor(st, build(ps), c["budget"], engine="sr", delay=c["delay"], drain=drain)
            det = r.alarm is not None and on is not None and r.alarm >= on
            rows.append(dict(**c, rep=rep, arm=n, detected=int(det), false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)),
                             exhausted=int(r.exhausted), spent_frac=r.spent / r.budget, requested=r.n_requested, pending=r.n_pending,
                             lag=(r.alarm - on) if det else (spec.n - on if on else np.nan), viol=int(n != "full_feedback" and r.spent > r.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    cells, base, reps = MODES[sys.argv[1]]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as p: rows = [x for ch in p.imap_unordered(work, [(i, c, base, reps) for i, c in enumerate(cells)]) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print(len(rows))
