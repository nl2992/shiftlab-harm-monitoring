"""Protocol 24 (docs/kdd_probe_protocol.md). Usage: elec|synth OUT.csv [workers]."""
import sys, itertools
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPaceProbe, run_monitor
H = dict(h=0.03, b=0.002, on_boost=1.0)
def work_elec(rep):
    import run_kdd_p15 as P, run_kdd_accel_real as AR
    ti = [i for ds, t, i in P.tasks() if t == "electricity:UP"][0]; seed = 99_880_000 + rep; st0 = P.stream("c5b", "electricity:UP", seed, False); st, Lb = AR.prefix_stream(st0, seed); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for nm, pol in (("hpp", DELinearPace(**H)), ("hpp_probe", DELinearPaceProbe(**H)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
                r = run_monitor(st, pol, budget, engine="sr", delay=delay, drain=True); al = r.alarm
                rows.append(dict(part="elec", delay=delay, budget=budget, arm=nm, rep=rep, nat_alarm=int(al is not None and al >= Lb), pre_alarm=int(al is not None and al < Lb), viol=int(r.spent > r.budget + 1e-9)))
    return rows
CELLS = [dict(family=f, scenario=s, mech=m, ratio=r) for f, s, m, r in itertools.product("AC", ("benign_then_harm", "benign_burst"), ("constant25", "constant100", "geometric25"), (1.0, 1.5))]
def work_synth(i):
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.stress import make_delays
    c = CELLS[i]; rows = []
    for rep in range(100):
        seed = 99_880_000 + 1000 * (100 + i) + rep; st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), seed); on = st.onset
        dl, d = (None, int(c["mech"][8:])) if c["mech"].startswith("constant") else (make_delays("geometric", st, 25, seed), 0)
        for nm, pol in (("hpp", DELinearPace(n_hat_ratio=c["ratio"], **H)), ("hpp_probe", DELinearPaceProbe(n_hat_ratio=c["ratio"], **H)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, 0.10, engine="sr", delay=d, delays=dl, drain=True); al = x.alarm
            rows.append(dict(part="synth", **c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; first = True
    f, jobs = (work_elec, range(30)) if mode == "elec" else (work_synth, range(len(CELLS)))
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(f, jobs)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; print(k + 1, flush=True)
    print("DONE", flush=True)
