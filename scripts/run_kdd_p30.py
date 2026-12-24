"""Protocol 30 (docs/kdd_protocol30.md). Usage: elig | tasks OUT.csv [workers]
elig: outcome-free eligibility (full-feedback alarm at delay 0, own-window rate and excess) -> outputs/p30/eligible.json
tasks: benign own-window prefix then the natural stream; arms hpp, de_cusum, fixed_reserve; seeds 99,995,000 + 1000*job + rep."""
import json, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from shiftlab.kdd.burst import Stream, StreamSpec
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, FixedReserve, FullFeedback, run_monitor
WARM = 200
ARMS = {"hpp": (DELinearPace, dict(h=0.03, b=0.002, on_boost=1.0)), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.002, on_boost=1.5)), "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6))}
_f = {}
def frame():
    if "f" not in _f: _f["f"] = pd.read_parquet("outputs/p30/streams.parquet")
    return _f["f"]
def make(target, seed):
    f = frame(); f = f[f.target == target].sort_values("index"); a = f.disagreement.to_numpy(bool); z = f.paired_cost.to_numpy(float); n = len(z) - WARM
    return Stream(StreamSpec("stable_null", family="A", n=n, n_val=WARM), a[WARM:], z[WARM:], np.ones(n), np.random.default_rng(seed).random(n), a[:WARM], np.ones(WARM), np.zeros(n), np.zeros(n), None)
def elig(t):
    st = make(t, 1); k = int(0.10 * st.spec.n); wa = np.asarray(st.disagree[:k], bool); wz = np.asarray(st.cost[:k], float)
    r = run_monitor(st, FullFeedback(), 0.1, engine="sr", delay=0, drain=True)
    return dict(task=t, n=int(st.spec.n), win_rate=float(wa.mean()), win_excess=float(wz.mean()), ff_alarm=int(r.alarm is not None))
def wt(a):
    ji, rep = a; t = TASKS[ji]; seed = 99_995_000 + 1000 * ji + rep; st0 = make(t, seed); n = st0.spec.n; k = max(int(0.10 * n), 100)
    win_a = np.asarray(st0.disagree[:k], bool); win_z = np.asarray(st0.cost[:k], float); rate = float(win_a.mean()); Lb = int(np.ceil(0.10 * n / rate))
    rng = np.random.default_rng([seed, 30]); starts = rng.integers(0, k - 50, int(np.ceil(Lb / 50))); ix = np.concatenate([np.arange(s, s + 50) for s in starts])[:Lb]; nn = Lb + n
    st = replace(st0, spec=replace(st0.spec, n=nn), disagree=np.concatenate([win_a[ix], st0.disagree]), cost=np.concatenate([win_z[ix], st0.cost]), price=np.concatenate([np.ones(Lb), st0.price]),
                 coins=np.random.default_rng(seed).random(nn), rho=np.zeros(nn), excess=np.zeros(nn)); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for nm, (A, kw) in ARMS.items():
                r = run_monitor(st, A(**kw), budget, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; kk = min(Lb, len(r.queried)); sp = float(st.price[:kk][np.asarray(r.queried)[:kk]].sum())
                rows.append(dict(task=t, delay=delay, budget=budget, arm=nm, rep=rep, Lb=Lb, n_nat=n, pre_alarm=int(al is not None and al < Lb), nat_alarm=int(al is not None and al >= Lb),
                                 rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
TASKS = json.load(open("outputs/p30/eligible.json"))["tasks"] if len(sys.argv) > 1 and sys.argv[1] == "tasks" else []
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "elig":
        ts = sorted(frame().target.unique(), key=str); w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
        with Pool(w) as p: rs = p.map(elig, ts)
        d = pd.DataFrame(rs); d.to_csv("outputs/p30/elig_facts.csv", index=False)
        ok = d[(d.ff_alarm == 1) & (d.win_rate >= 0.01) & (d.win_excess <= 0.1)]; ok2 = ok[ok.win_rate >= 0.02]
        json.dump(dict(tasks=list(ok.task), tasks_rate002=list(ok2.task), rule="ff_alarm==1 & win_rate>=0.01 & win_excess<=0.1"), open("outputs/p30/eligible.json", "w"), indent=1)
        print(len(ts), "candidates;", int((d.ff_alarm == 1).sum()), "informative;", len(ok), "eligible;", len(ok2), "with rate>=0.02")
    else:
        out = sys.argv[2]; first = True; jobs = [(ji, rep) for ji in range(len(TASKS)) for rep in range(30)]
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as p:
            for k, ch in enumerate(p.imap_unordered(wt, jobs)):
                pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; print(f"job {k+1}/{len(jobs)}", flush=True)
        print("DONE", flush=True)
