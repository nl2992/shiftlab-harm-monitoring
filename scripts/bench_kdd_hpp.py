"""U13: engineering cost of hpp and the accelerated arm. CPU time (process_time, robust to a shared machine) and peak RSS per run. Usage: [out.txt]."""
import resource, sys, time
import numpy as np
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, DELinearPaceAccel, run_monitor
ARMS = {"de": lambda: DECuSumStyle(h=0.05, b=0.002, on_boost=1.5), "hpp": lambda: DELinearPace(h=0.03, b=0.002, on_boost=1.0), "hpp_accel": lambda: DELinearPaceAccel(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0)}
out = []
def P(s): print(s, flush=True); out.append(s)
P("n, delay, arm: CPU us/event (median of 3), peak RSS MB (process high-water mark so far), alarm, labels bought")
for n in (10_000, 100_000, 1_000_000):
    st = make_stream(StreamSpec("stable_null", family="A", n=n, n_val=400), 90_900_000 + n)
    for delay in (0, 100, 5000):
        for nm, mk in ARMS.items():
            ts = []
            for _ in range(3):
                t = time.process_time(); r = run_monitor(st, mk(), 0.10, engine="sr", delay=delay, drain=True); ts.append(time.process_time() - t)
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
            P(f"{n:>9} d={delay:<5} {nm:10s} {1e6 * np.median(ts) / n:7.1f} us/event  rss {rss:6.0f} MB  alarm {r.alarm}  bought {r.n_requested}  pending_end {r.n_pending}")
open("docs/kdd_cost_raw.txt", "w").write("\n".join(out) + "\n")
