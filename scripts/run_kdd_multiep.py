"""Multi-episode downstream-detection experiment (docs/kdd_protocol3.md). Usage: MODE OUT.csv [workers]  MODE in dev|confirm.
dev: seeds 87,000,000+, 40 reps, family A, smoke/development only (no gates). confirm: seeds 88,000,000+, 400 reps (A), 200 reps (C)."""
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_ablate as ab
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream, EPS
from shiftlab.kdd.monitor import run_monitor
ARMS = ["de", "v2", "de_pa", "v2_nopause", "fixed_reserve", "paced_gate", "full_feedback"]
def cells(fam):
    c = []
    for sc in ("benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"):
        c += [dict(scenario=sc, harm=h, onset=o, delay=d, budget=r, family=fam) for h in ("strong", "moderate") for o in (0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    c += [dict(scenario="harm_recover_harm", harm="strong", onset=o, delay=d, budget=r, family=fam) for o in (0.25, 0.5) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    return c
MODES = {"dev": (cells("A"), 87_000_000, 40), "confirm": (cells("A") + cells("C"), 88_000_000, None)}
def work(a):
    i, c, base, reps = a; rows = []
    reps = reps or (400 if c["family"] == "A" else 200)
    for rep in range(reps):
        spec = StreamSpec(c["scenario"], family=c["family"], harm=c["harm"], onset_frac=c["onset"])
        st = make_stream(spec, base + 1000 * i + rep); on = st.onset; n = spec.n
        for nm in ARMS:
            kind, ps = ab.ARMS[nm]
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True, record=True)
            al = r.alarm; det = al is not None and al >= on
            k = min(on, len(r.queried)); spent_on = float(st.price[:k][r.queried[:k]].sum()) if k else 0.0
            end = al if det else n
            loss = int((st.excess[on:end] > EPS + 1e-12).sum())
            row = dict(**c, rep=rep, arm=nm, detected=int(det), pre_alarm=int(al is not None and al < on), alarm=-1 if al is None else al, onset_idx=on,
                       exh_pre_onset=int(r.t_exhaust is not None and r.t_exhaust < on), rem_at_onset=np.nan if (al is not None and al < on) else 1 - spent_on / r.budget,
                       loss=loss, rec300=int(det and al - on <= 300), rec600=int(det and al - on <= 600), exhausted=int(r.exhausted), spent_frac=r.spent / r.budget,
                       viol=int(nm != "full_feedback" and r.spent > r.budget + 1e-9))
            if c["scenario"] == "harm_recover_harm":
                row["ep1"] = int(al is not None and on <= al < on + spec.duration); row["ep2"] = int(al is not None and al >= on + 2 * spec.duration)
            rows.append(row)
    return rows
if __name__ == "__main__":
    cl, base, reps = MODES[sys.argv[1]]; first = True; n = 0
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as p:
        for k, ch in enumerate(p.imap_unordered(work, [(i, c, base, reps) for i, c in enumerate(cl)])):
            pd.DataFrame(ch).to_csv(sys.argv[2], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(cl)} rows {n}", flush=True)
    print("DONE", n, flush=True)
