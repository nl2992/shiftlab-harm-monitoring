"""R1 Exp C part 2 + V4 (docs/kdd_expc2_protocol.md). Usage: part1|part2|calib OUT.csv"""
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
from shiftlab.kdd.stress import with_noisy_rho, with_proxy
V2 = dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)
A = {"v4@sr": (("v4", dict(V2)), "sr"), "v2@sr": (("v2", dict(V2)), "sr"), "de_cusum@mix": (("de", dict(h=0.05, b=0.001, on_boost=1.5)), "mix"),
     "fixed_reserve@sr": (("fres", dict(reserve_frac=0.5, release_frac=0.6)), "sr"), "paced_gate@sr": (("paced", {}), "sr"), "full_feedback@mix": (("ff", {}), "mix")}
def pol(spec):
    if spec[0] == "v4n":
        from shiftlab.kdd.monitor import V4ProxyTwoTimescale
        return V4ProxyTwoTimescale(beta=0.3, lo=0.7, hi=1.5, **spec[1])
    if spec[0] == "v4":
        from shiftlab.kdd.monitor import V4ProxyTwoTimescale
        return V4ProxyTwoTimescale(**spec[1])
    return build(spec)
def part1_cells():
    return [dict(scenario=s, corr=c, budget=r) for s in ("harmful_burst", "silent_deterioration", "benign_burst", "stable_null") for c in (0.0, 0.3, 0.5, 0.7) for r in (0.05, 0.10, 0.20)]
def part2_cells():
    c = [dict(scenario=s, cond="none", budget=r) for s in ("benign_then_harm", "harm_recover_harm") for r in (0.10, 0.20)]
    c += [dict(scenario="harmful_burst", cond=k, budget=r) for k in ("k30", "thin0.5", "dup2") for r in (0.10, 0.20)]
    return c
def row(c, rep, n, st, r, arm):
    on = st.onset
    return dict(**c, rep=rep, arm=arm, detected=int(r.alarm is not None and on is not None and r.alarm >= on),
                false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)), exhausted=int(r.exhausted), viol=int(arm != "full_feedback@mix" and r.spent > r.budget + 1e-9))
def work1(a):
    i, c = a; rows = []
    for rep in range(200):
        st0 = make_stream(StreamSpec(c["scenario"], family="A", harm="strong"), 77_000_000 + 1000 * i + rep)
        st = with_proxy(st0, c["corr"], 77_000_000 + 1000 * i + rep)
        for n, (ps, eng) in A.items():
            rows.append(row(c, rep, 2400, st, run_monitor(st, pol(ps), c["budget"], engine=eng), n))
    return rows
def work2(a):
    i, c = a; rows = []
    for rep in range(200):
        seed = 78_000_000 + 1000 * i + rep
        st = make_stream(StreamSpec(c["scenario"], family="A", harm="strong"), seed)
        if c["cond"] == "k30": st = with_noisy_rho(st, k=30, seed=seed)
        elif c["cond"] == "thin0.5": st = with_noisy_rho(st, scale=0.5, seed=seed)
        elif c["cond"] == "dup2": st = with_noisy_rho(st, scale=2.0, seed=seed)
        st = with_proxy(st, 0.0, seed)
        for n in ("v2@sr", "v4@sr", "de_cusum@mix", "fixed_reserve@sr", "paced_gate@sr", "full_feedback@mix"):
            ps, eng = A[n]; rows.append(row(c, rep, 2400, st, run_monitor(st, pol(ps), c["budget"], engine=eng), n))
    return rows
def workc(a):
    ci, start = a; corr, r = [(0.0, .1), (0.0, .2), (0.5, .1), (0.5, .2)][ci]; rows = []
    for k in range(start, start + 250):
        seed = 77_500_000 + 10_000 * ci + k
        st = with_proxy(make_stream(StreamSpec("boundary_burst", family="A", harm="strong"), seed), corr, seed)
        res = run_monitor(st, pol(A["v4@sr"][0]), r, engine="sr")
        rows.append(dict(corr=corr, budget=r, path=k, alarm=int(res.alarm is not None), viol=int(res.spent > res.budget + 1e-9)))
    return rows
A3_ = {"v4n@sr": (("v4n", dict(V2)), "sr"), "v2@sr": A["v2@sr"], "de_cusum@mix": A["de_cusum@mix"]}
def part3_cells():
    return [dict(scenario=s, corr=c, budget=r) for s in ("harmful_burst", "benign_burst", "silent_deterioration") for c in (0.0, 0.5, 0.7) for r in (0.05, 0.10, 0.20)]
def work3(a):
    i, c = a; rows = []
    for rep in range(200):
        seed = 79_500_000 + 1000 * i + rep
        st = with_proxy(make_stream(StreamSpec(c["scenario"], family="A", harm="strong"), seed), c["corr"], seed)
        for n, (ps, eng) in A3_.items(): rows.append(row(c, rep, 2400, st, run_monitor(st, pol(ps), c["budget"], engine=eng), n))
    return rows
def workc3(a):
    ci, start = a; corr, r = [(0.0, .1), (0.0, .2), (0.5, .1), (0.5, .2)][ci]; rows = []
    for k in range(start, start + 250):
        seed = 79_900_000 + 10_000 * ci + k
        st = with_proxy(make_stream(StreamSpec("boundary_burst", family="A", harm="strong"), seed), corr, seed)
        res = run_monitor(st, pol(A3_["v4n@sr"][0]), r, engine="sr")
        rows.append(dict(corr=corr, budget=r, path=k, alarm=int(res.alarm is not None), viol=int(res.spent > res.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    f, jobs = {"part1": (work1, list(enumerate(part1_cells()))), "part2": (work2, list(enumerate(part2_cells()))),
               "calib": (workc, [(ci, s) for ci in range(4) for s in range(0, 3000, 250)]),
               "part3": (work3, list(enumerate(part3_cells()))), "calib3": (workc3, [(ci, s) for ci in range(4) for s in range(0, 3000, 250)])}[mode]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 8) as p: rows = [x for ch in p.imap_unordered(f, jobs) for x in ch]
    pd.DataFrame(rows).to_csv(out, index=False); print(len(rows))
