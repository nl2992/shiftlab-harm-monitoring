"""Protocol 12. Usage: misspec|misspec2|calib OUT.csv [workers]. misspec2 = amendment 1 (richer metrics, delay mechanisms)."""
import sys
from multiprocessing import Pool
import numpy as np
import pandas as pd
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, RollingHorizonHPP, run_monitor
from shiftlab.kdd.stress import make_delays
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
MCELLS = [(sc, d, r) for sc in ("benign_then_harm", "benign_burst") for d in (25, 100) for r in (0.5, 0.75, 1.0, 1.5, 2.0)]
def wm(i):
    sc, d, r = MCELLS[i]; rows = []
    for rep in range(200):
        st = make_stream(StreamSpec(sc, family="A", harm="strong"), 97_000_000 + 1000 * i + rep); on = st.onset
        for nm, pol in (("hpp", DELinearPace(n_hat_ratio=r, **HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, drain=True); al = x.alarm
            rows.append(dict(scenario=sc, delay=d, ratio=r, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return rows

MECHS = ("constant25", "constant100", "geometric25", "bursty25")
MCELLS2 = [(sc, m, r) for sc in ("benign_then_harm", "benign_burst") for m in MECHS for r in (0.5, 0.75, 1.0, 1.5, 2.0)]
def _delays(m, st, seed):
    if m.startswith("constant"): return None, int(m[8:])
    return make_delays(m[:-2], st, 25, seed), 0
def wm2(i):
    """Amendment 1: per-path metrics for hpp (n_hat = r n) and DE-CuSum on identical streams and delays (reveal order for random delays)."""
    sc, m, r = MCELLS2[i]; rows = []
    for rep in range(200):
        seed = 97_000_000 + 1000 * i + rep; st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed); on = st.onset; n = st.spec.n; dl, d = _delays(m, st, seed)
        for nm, pol in (("hpp", DELinearPace(n_hat_ratio=r, **HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, delays=dl, drain=True, record=True); al = x.alarm
            det = al is not None and on is not None and al >= on; k = min(on or 0, len(x.queried)); spent_on = float(st.price[:k][x.queried[:k]].sum()) if on else np.nan
            rows.append(dict(scenario=sc, mech=m, ratio=r, rep=rep, seed=seed, arm=nm, detected=int(det), pre_alarm=int(al is not None and (on is None or al < on)), alarm=-1 if al is None else int(al),
                             onset_idx=-1 if on is None else int(on), lag=(al - on) if det else ((n - on) if on else np.nan), exhausted=int(x.exhausted),
                             exh_before_onset=int(x.t_exhaust is not None and on is not None and x.t_exhaust < on), spent_frac=x.spent / x.budget,
                             rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - spent_on / x.budget, viol=int(x.spent > x.budget + 1e-9)))
    return rows

def wm3(i):
    """Amendment 2: rolling-horizon HPP (never reads n) on the cell (scenario, mechanism) with the seeds of the r = 1.0 cell of misspec2, so DE-CuSum and hpp(r = 1) rows pair by seed."""
    sc, m = [(a, b) for a in ("benign_then_harm", "benign_burst") for b in MECHS][i]; j = MCELLS2.index((sc, m, 1.0)); rows = []
    for rep in range(200):
        seed = 97_000_000 + 1000 * j + rep; st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed); on = st.onset; n = st.spec.n; dl, d = _delays(m, st, seed)
        x = run_monitor(st, RollingHorizonHPP(**HPP), 0.10, engine="sr", delay=d, delays=dl, drain=True, record=True); al = x.alarm
        det = al is not None and on is not None and al >= on; k = min(on or 0, len(x.queried)); spent_on = float(st.price[:k][x.queried[:k]].sum()) if on else np.nan
        rows.append(dict(scenario=sc, mech=m, ratio="rolling", rep=rep, seed=seed, arm="hpp_rolling", detected=int(det), pre_alarm=int(al is not None and (on is None or al < on)), alarm=-1 if al is None else int(al),
                         onset_idx=-1 if on is None else int(on), lag=(al - on) if det else ((n - on) if on else np.nan), exhausted=int(x.exhausted),
                         exh_before_onset=int(x.t_exhaust is not None and on is not None and x.t_exhaust < on), spent_frac=x.spent / x.budget,
                         rem_at_onset=np.nan if (on is None or (al is not None and al < on)) else 1 - spent_on / x.budget, viol=int(x.spent > x.budget + 1e-9)))
    return rows

PMECHS = ("geometric", "bursty", "tariff", "outcome")
PCELLS = [(sc, m, bud, o) for sc in ("harmful_burst", "benign_then_harm") for m in PMECHS for bud in (0.10, 0.20) for o in ("reveal", "prefix")]
def wp(i):
    """Amendment 3 (Part C): detection power under random delays. hpp (r = 1) and DE-CuSum, event vs reveal order, seeds 98,000,000 + 1000 * cell + rep."""
    sc, m, bud, order = PCELLS[i]; rows = []
    for rep in range(200):
        seed = 98_000_000 + 1000 * i + rep; st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed); on = st.onset; n = st.spec.n; dl = make_delays(m, st, 25, seed)
        for nm, pol in (("hpp", DELinearPace(**HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, bud, engine="sr", delays=dl, drain=True, order=order); al = x.alarm
            det = al is not None and on is not None and al >= on
            rows.append(dict(scenario=sc, mech=m, budget=bud, order=order, rep=rep, arm=nm, detected=int(det), pre_alarm=int(al is not None and (on is None or al < on)), alarm=-1 if al is None else int(al),
                             onset_idx=-1 if on is None else int(on), lag=(al - on) if det else ((n - on) if on else np.nan), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return rows
CONFIGS = ([("C", m, r) for m in ("constant", "geometric", "bursty", "tariff", "outcome") for r in (0.10, 0.20)] + [("B", "constant", 0.10), ("B", "constant", 0.20), ("A", "geometric", 0.20), ("A", "outcome", 0.20)])
PATHS, CHUNK = 2000, 250
def wc(a):
    ci, start = a; fam, mech, r = CONFIGS[ci]; rows = []
    for k in range(start, start + CHUNK):
        st = make_stream(StreamSpec("boundary_burst", family=fam), 97_500_000 + 40_000 * ci + k); dl = make_delays(mech, st, 25, 97_500_000 + 40_000 * ci + k)
        for order in ("reveal", "prefix"):
            x = run_monitor(st, DELinearPace(**HPP), r, engine="sr", delays=dl, drain=True, order=order)
            rows.append(dict(config=ci, family=fam, mech=mech, r=r, order=order, path=k, alarm=int(x.alarm is not None), exhausted=int(x.exhausted), violation=int(x.spent > x.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode = sys.argv[1]; jobs = list(range(len(MCELLS))) if mode == "misspec" else list(range(len(MCELLS2))) if mode == "misspec2" else list(range(8)) if mode == "misspec3" else list(range(len(PCELLS))) if mode == "power" else [(ci, s) for ci in range(len(CONFIGS)) for s in range(0, PATHS, CHUNK)]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as p: rows = [x for ch in p.imap_unordered(wm if mode == "misspec" else wm2 if mode == "misspec2" else wm3 if mode == "misspec3" else wp if mode == "power" else wc, jobs) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print("DONE", len(rows))
