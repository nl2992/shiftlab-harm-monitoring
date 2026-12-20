"""Protocol 4 (docs/kdd_protocol4.md): fresh-seed confirmation of horizon-paced pausing (hpp). Usage: OUT.csv [workers]. Seeds 89,400,000 + 1000*cell + rep."""
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_ablate as ab
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream, EPS
from shiftlab.kdd.monitor import run_monitor
ARMS = {"de": ab.ARMS["de"], "de_tuned": ("de", dict(h=0.05, b=0.001, on_boost=1.5)), "v2": ab.ARMS["v2"], "hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "fixed_reserve": ab.ARMS["fixed_reserve"]}
def cells(fam):
    c = []
    for sc in ("benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"):
        c += [dict(scenario=sc, onset=o, delay=d, budget=r, family=fam) for o in (0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    c += [dict(scenario="harm_recover_harm", onset=o, delay=d, budget=r, family=fam) for o in (0.25, 0.5) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    c += [dict(scenario="harmful_burst", onset=o, delay=d, budget=r, family=fam) for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    c += [dict(scenario="benign_burst", onset=o, delay=d, budget=r, family=fam) for o in (0.25, 0.5, 0.75) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    c += [dict(scenario="stable_null", onset=0.5, delay=d, budget=r, family=fam) for d in (0, 25, 100, 200) for r in (0.10, 0.20)]
    return c
CELLS = cells("A") + cells("C"); BASE = 89_400_000; REPS = {"A": 200, "C": 100}
COLS = ["scenario", "onset", "delay", "budget", "family", "rep", "arm", "detected", "pre_alarm", "alarm", "onset_idx", "lag", "exhausted", "spent_frac", "rem_at_onset", "viol", "ep1"]
def work(a):
    i, c = a; rows = []; reps = REPS[c["family"]]
    for rep in range(reps):
        spec = StreamSpec(c["scenario"], family=c["family"], harm="strong", onset_frac=c["onset"]); st = make_stream(spec, BASE + 1000 * i + rep); on = st.onset; n = spec.n
        for nm, (kind, ps) in ARMS.items():
            r = run_monitor(st, build((kind, ps)), c["budget"], engine="sr", delay=c["delay"], drain=True, record=True); al = r.alarm
            det = al is not None and on is not None and al >= on; k = min(on or 0, len(r.queried)); spent_on = float(st.price[:k][r.queried[:k]].sum()) if on else np.nan
            row = dict(**c, rep=rep, arm=nm, detected=int(det), pre_alarm=int(al is not None and (on is None or al < on)), alarm=-1 if al is None else al, onset_idx=-1 if on is None else on,
                       lag=(al - on) if det else ((n - on) if on else np.nan), exhausted=int(r.exhausted), spent_frac=r.spent / r.budget,
                       rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - spent_on / r.budget, viol=int(r.spent > r.budget + 1e-9))
            if c["scenario"] == "harm_recover_harm": row["ep1"] = int(al is not None and on <= al < on + spec.duration)
            rows.append(row)
    return rows
if __name__ == "__main__":
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, list(enumerate(CELLS)))):
            df = pd.DataFrame(ch).reindex(columns=COLS)
            df.to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
