"""T11/T12: equal-tuning-budget baselines and held-out frontier (docs/kdd_baselines_protocol.md).
Usage: tune OUT.csv [workers] | select TUNE.csv PICKS.json | eval PICKS.json OUT.csv [workers]"""
import itertools, json, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
def grid(kind, **axes): return [(kind, dict(zip(axes, v))) for v in itertools.product(*axes.values())]
FAM = {  # 12 configurations per family (paced_gate has no knob: 1)
    "de": grid("de", h=(0.03, 0.05, 0.1), b=(0.001, 0.002), on_boost=(1.5, 2.0)),
    "v2": grid("v2", kappa=(3.0,), up=(1.0, 1.5, 2.0), down=(0.25, 0.5), lam=(0.0,), h=(0.05,), b=(0.001, 0.002)),
    "v2_noburst": grid("v2", kappa=(1e9,), up=(1.0, 1.5, 2.0), down=(0.25, 0.5), lam=(0.0,), h=(0.05,), b=(0.001, 0.002)),
    "de_linpace": grid("delin", h=(0.03, 0.05), b=(0.001, 0.002), on_boost=(1.0, 1.5, 2.0)),
    "de_reserve": grid("dres", reserve_frac=(0.2, 0.3, 0.5), release_frac=(0.5, 0.7), h=(0.05,), b=(0.001, 0.002), on_boost=(1.5,)),
    "de_pendcap": grid("dpend", max_pending=(10, 25, 50), h=(0.03, 0.05), b=(0.002,), on_boost=(1.5, 2.0)),
    "fixed_reserve": grid("fres", reserve_frac=(0.3, 0.5, 0.7), release_frac=(0.5, 0.6, 0.7, 0.8)),
    "paced_gate": [("paced", {})],
}
TUNE_CELLS = [dict(scenario=s, delay=d) for s in ("benign_then_harm", "benign_burst") for d in (25, 100)]
EVAL_CELLS = [dict(scenario=s, delay=d) for s in ("benign_then_harm", "repeated_benign_then_harm", "benign_then_silent", "benign_burst") for d in (25, 100, 200)]
def one(fam, ci, scenario, delay, seed, harm="strong", onset=0.5, budget=0.10, family="A"):
    kind, kw = FAM[fam][ci]; st = make_stream(StreamSpec(scenario, family=family, harm=harm, onset_frac=onset), seed); on = st.onset
    r = run_monitor(st, build((kind, kw)), budget, engine="sr", delay=delay, drain=True)
    al = r.alarm; return dict(family=fam, cfg=ci, params=json.dumps(kw), scenario=scenario, delay=delay, detected=int(al is not None and on is not None and al >= on),
                              pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r.exhausted), viol=int(r.spent > r.budget + 1e-9))
def work_tune(a):
    fam, ci, ti, reps = a; c = TUNE_CELLS[ti]; return [one(fam, ci, c["scenario"], c["delay"], 89_100_000 + 1000 * ti + rep) for rep in range(reps)]
def work_eval(a):
    fam, ci, ti, reps = a; c = EVAL_CELLS[ti]; return [one(fam, ci, c["scenario"], c["delay"], 89_200_000 + 1000 * ti + rep) for rep in range(reps)]
def pick(df):
    out = {}
    for fam, g in df.groupby("family"):
        late = g[g.scenario == "benign_then_harm"].groupby("cfg").detected.mean(); exh = g[g.scenario == "benign_burst"].groupby("cfg").exhausted.mean()
        s = pd.DataFrame({"det": late, "exh": exh}).dropna(); s["J"] = s.det - s.exh
        eff = s[[not ((s.det >= r.det) & (s.exh <= r.exh) & ((s.det > r.det) | (s.exh < r.exh))).any() for r in s.itertuples()]]
        ids = {int(eff.det.idxmax()), int(eff.exh.idxmin()), int(eff.J.idxmax())}; out[fam] = sorted(ids)
    return out
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "tune":
        jobs = [(f, ci, ti, 60) for f in FAM for ci in range(len(FAM[f])) for ti in range(len(TUNE_CELLS))]
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as p: rows = [x for ch in p.imap_unordered(work_tune, jobs) for x in ch]
        pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print("DONE", len(rows))
    elif mode == "select":
        picks = pick(pd.read_csv(sys.argv[2])); json.dump(picks, open(sys.argv[3], "w"), indent=1); print(picks)
    else:
        picks = json.load(open(sys.argv[2])); jobs = [(f, ci, ti, 300) for f, ids in picks.items() for ci in ids for ti in range(len(EVAL_CELLS))]
        first = True
        with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 8) as p:
            for ch in p.imap_unordered(work_eval, jobs):
                pd.DataFrame(ch).to_csv(sys.argv[3], mode="w" if first else "a", header=first, index=False); first = False
        print("DONE")
