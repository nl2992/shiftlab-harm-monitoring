"""Protocol 26 (docs/kdd_certified_protocol.md). Usage: OUT.csv [workers]."""
import sys, itertools
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DECuSumStyle, DELinearPace, CertifiedHPP, run_monitor
H = dict(h=0.03, b=0.002, on_boost=1.0); WS = 100; N = 2400
CELLS = list(itertools.product(("benign_then_harm", "repeated_benign_then_harm", "benign_burst", "harmful_burst"), ("unit", "variable"), (0.10, 0.20)))
class Rec:
    def __init__(self, base): self.base = base; self.log = []
    def __getattr__(self, k): return getattr(self.base, k)
    def reset(self, *a, **k): return self.base.reset(*a, **k)
    def rate(self, ctx): q = self.base.rate(ctx); self.log.append((ctx.t, q, ctx.remaining)); return q
    def observe(self, *a, **k): return self.base.observe(*a, **k)
def work(i):
    sc, tar, bud = CELLS[i]; rows = []
    for rep in range(100):
        seed = 99_900_000 + 1000 * i + rep; st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed, tar); on = st.onset; t0 = on if on is not None else N // 2
        mu = st.rho * float(np.mean(st.val_price)); cps = np.flatnonzero(np.diff(st.rho) != 0) + 1
        since = np.array([(t - cps[cps <= t].max()) if (cps <= t).any() else 10**9 for t in range(N)])
        for nm, mk in (("hpp", lambda: DELinearPace(**H)), ("hpp_certified", lambda: CertifiedHPP(w_s=WS, **H)), ("de", lambda: DECuSumStyle(h=0.05, b=0.002, on_boost=1.5))):
            pol = Rec(mk()); r = run_monitor(st, pol, bud, engine="sr", delay=25, drain=True, record=True, stop_at_alarm=False); al = None
            r2 = run_monitor(st, mk(), bud, engine="sr", delay=25, drain=True); al = r2.alarm
            L = np.array(pol.log); k_ok = k_tot = 0
            if nm != "de":
                for t, q, rem in L:
                    t = int(t)
                    if t < t0 and q > 0 and 0.02 < q < 1.0 and since[t] >= WS and rem > 0:
                        k_tot += 1; k_ok += int(q * mu[t] * (N - t) / rem > 1.0 + 1e-9)
            kk = min(t0, len(r.queried)); spent = float(np.sum(st.price[:kk][np.asarray(r.queried)[:kk]])); 
            rows.append(dict(scenario=sc, tariffs=tar, budget=bud, rep=rep, arm=nm, detected=int(al is not None and on is not None and al >= on), pre_alarm=int(al is not None and (on is None or al < on)), exhausted=int(r2.exhausted),
                             rem_at_t0=1 - spent / r.budget, k_steps=k_tot, k_over1=k_ok, viol=int(r2.spent > r2.budget + 1e-9)))
    return rows
if __name__ == "__main__":
    first = True
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(work, range(len(CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; print(k + 1, "/", len(CELLS), flush=True)
    print("DONE", flush=True)
