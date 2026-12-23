"""Protocol 28 (docs/kdd_reviewer8_protocol.md). Usage: horizon|pending OUT.csv [workers]. (The P27 replication and the dose-response use run_kdd_p27.py with REPS/MULT/BASE arguments.)"""
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPacePending, run_monitor
from shiftlab.kdd.stress import make_delays
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
MECHS = ("constant25", "constant100", "geometric25", "bursty25")
def _delays(m, st, seed):
    if m.startswith("constant"): return None, int(m[8:])
    return make_delays(m[:-2], st, 25, seed), 0
def one(sc, fam, m, seed, pols, budget=0.10):
    st = make_stream(StreamSpec(sc, family=fam, harm="strong"), seed); on = st.onset; n = st.spec.n; dl, d = _delays(m, st, seed); rows = []
    for nm, pol in pols:
        x = run_monitor(st, pol, budget, engine="sr", delay=d, delays=dl, drain=True, record=True); al = x.alarm
        rows.append(dict(arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), exh_before_onset=int(x.t_exhaust is not None and on is not None and x.t_exhaust < on), viol=int(x.spent > x.budget + 1e-9)))
    return rows
HC = [(m, r) for m in MECHS for r in (0.9, 1.0, 1.1, 1.25)]
def wh(i):
    m, r = HC[i]; out = []
    for rep in range(200):
        seed = 99_920_000 + 1000 * i + rep
        for row in one("benign_then_harm", "A", m, seed, [("hpp", DELinearPace(n_hat_ratio=r, **HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))]): out.append(dict(row, mech=m, ratio=r, rep=rep))
    return out
import itertools
PC = [dict(scenario=sc, family=f, mech=m, mean=d, order=o) for sc, f, m, d, o in itertools.product(("benign_burst", "benign_then_harm"), "AC", ("geometric", "bursty"), (25, 100), ("prefix", "reveal"))]
def wp(i):
    c = PC[i]; out = []
    for rep in range(200):
        seed = 99_940_000 + 1000 * i + rep; st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), seed); on = st.onset; dl = make_delays(c["mech"], st, c["mean"], seed)
        for nm, pol in (("hpp", DELinearPace(**HPP)), ("hpp_pending", DELinearPacePending(**HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delays=dl, drain=True, order=c["order"]); al = x.alarm
            out.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return out
EC = [dict(scenario=sc, family=f, mech=m, mean=d) for sc, f, (m, d) in itertools.product(("harmful_burst", "harm_recover_harm", "benign_then_harm", "benign_burst"), "AC", (("constant", 25), ("constant", 100), ("geometric", 25), ("geometric", 100), ("bursty", 25), ("bursty", 100)))]
def we(i):
    c = EC[i]; out = []
    for rep in range(200):
        seed = 99_960_000 + 1000 * i + rep; spec = StreamSpec(c["scenario"], family=c["family"], harm="strong"); st = make_stream(spec, seed); on = st.onset
        dl, d = (None, c["mean"]) if c["mech"] == "constant" else (make_delays(c["mech"], st, c["mean"], seed), 0)
        for nm, pol in (("hpp", DELinearPace(**HPP)), ("hpp_pending", DELinearPacePending(**HPP)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, delays=dl, drain=True, order="prefix"); al = x.alarm
            ep1 = int(al is not None and on is not None and on <= al < on + spec.duration) if c["scenario"] == "harm_recover_harm" else -1
            out.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), ep1=ep1, pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return out
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; f, N = {"horizon": (wh, len(HC)), "pending": (wp, len(PC)), "extend": (we, len(EC))}[mode]; first = True
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as p:
        for k, ch in enumerate(p.imap_unordered(f, range(N))):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; print(f"cell {k+1}/{N}", flush=True)
    print("DONE", flush=True)
