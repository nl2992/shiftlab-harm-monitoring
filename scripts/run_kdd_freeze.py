"""Protocol 25 (docs/kdd_freeze_protocol.md). Usage: synth|elec|panel OUT.csv [workers]."""
import sys, itertools
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPaceFreeze, run_monitor
H = dict(h=0.03, b=0.002, on_boost=1.0)
CELLS = [dict(family=f, scenario=s, mech=m, mean=d, budget=b) for f, s, (m, d), b in itertools.product("AC", ("benign_then_harm", "benign_burst", "harmful_burst"), (("constant", 25), ("constant", 100), ("geometric", 25), ("tariff", 25)), (0.10, 0.20))]
def work_synth(i):
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.stress import make_delays
    c = CELLS[i]; rows = []
    for rep in range(100):
        seed = 99_890_000 + 1000 * i + rep; st = make_stream(StreamSpec(c["scenario"], family=c["family"], harm="strong"), seed); on = st.onset
        dl, d = (None, c["mean"]) if c["mech"] == "constant" else (make_delays(c["mech"], st, c["mean"], seed), 0)
        for nm, pol in (("hpp", DELinearPace(**H)), ("hpp_freeze", DELinearPaceFreeze(**H)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            x = run_monitor(st, pol, c["budget"], engine="sr", delay=d, delays=dl, drain=True, order="prefix" if c["mech"] != "constant" else "reveal"); al = x.alarm
            rows.append(dict(**c, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(x.exhausted), viol=int(x.spent > x.budget + 1e-9)))
    return rows
def work_elec(rep):
    import run_kdd_p15 as P, run_kdd_accel_real as AR
    seed = 99_880_000 + rep; st0 = P.stream("c5b", "electricity:UP", seed, False); st, Lb = AR.prefix_stream(st0, seed); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            for nm, pol in (("hpp", DELinearPace(**H)), ("hpp_freeze", DELinearPaceFreeze(**H)), ("de", DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
                r = run_monitor(st, pol, budget, engine="sr", delay=delay, drain=True); al = r.alarm
                rows.append(dict(delay=delay, budget=budget, arm=nm, rep=rep, nat_alarm=int(al is not None and al >= Lb), pre_alarm=int(al is not None and al < Lb), viol=int(r.spent > r.budget + 1e-9)))
    return rows
def work_panel(a):
    import run_kdd_p15 as P, run_kdd_accel_real as AR
    ds, t, ti, rep = a; seed = P.BASE + 1000 * ti + rep; st0 = P.stream(ds, t, seed, False); st, Lb = AR.prefix_stream(st0, seed); rows = []
    for delay in (25, 100):
        for budget in (0.05, 0.10):
            r = run_monitor(st, DELinearPaceFreeze(**H), budget, engine="sr", delay=delay, drain=True, record=True); al = r.alarm; k = min(Lb, len(r.queried)); sp = float(st.price[:k][r.queried[:k]].sum())
            rows.append(dict(ds=ds, task=str(t), delay=delay, budget=budget, arm="hpp_freeze@sr", rep=rep, nat_alarm=int(al is not None and al >= Lb), pre_alarm=int(al is not None and al < Lb), rem_at_prefix_end=np.nan if (al is not None and al < Lb) else 1 - sp / r.budget, viol=int(r.spent > r.budget + 1e-9)))
    return rows
def informative():
    import run_kdd_p15 as P
    c = pd.read_csv("artifacts/kdd_raw/p15_chron.csv.gz"); ff = c[(c.arm == "full_feedback@sr") & (c.delay == 0) & (c.nat_alarm == 1)]; keep = set(zip(ff.ds, ff.task.astype(str)))
    return [(ds, t, i) for ds, t, i in P.tasks() if (ds, str(t)) in keep]
if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]; first = True
    if mode == "synth": f, jobs = work_synth, list(range(len(CELLS)))
    elif mode == "elec": f, jobs = work_elec, list(range(30))
    else: f, jobs = work_panel, [(ds, t, i, rep) for ds, t, i in informative() for rep in range(20)]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(f, jobs)):
            pd.DataFrame(ch).to_csv(out, mode="w" if first else "a", header=first, index=False); first = False; print(k + 1, "/", len(jobs), flush=True)
    print("DONE", flush=True)
