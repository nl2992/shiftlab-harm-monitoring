"""Electricity-UP mechanism (ARIS round 4 todo 3): per-window purchase rate q, pause fraction (S<0) and demand estimate, HPP vs DE-CuSum vs HPP with fixed demand; Protocol 15 prefix design, delay 25, budget 10%, 20 reps."""
import sys, numpy as np
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import run_kdd_p15 as P, run_kdd_accel_real as AR
from shiftlab.kdd.monitor import run_monitor, DELinearPace, DECuSumStyle
class Rec:
    def __init__(self, base): self.base = base; self.log = []
    def __getattr__(self, k): return getattr(self.base, k)
    def reset(self, *a, **k): return self.base.reset(*a, **k)
    def rate(self, ctx):
        q = self.base.rate(ctx); d = float(np.mean(self.base.win)) if hasattr(self.base, "win") else np.nan
        self.log.append((ctx.t, q, float(self.base.S < 0), d, ctx.remaining)); return q
    def observe(self, *a, **k): return self.base.observe(*a, **k)
ti = [i for ds, t, i in P.tasks() if t == "electricity:UP"][0]
ARMS = {"hpp": lambda: DELinearPace(h=0.03, b=0.002, on_boost=1.0), "hpp_fixed_demand": lambda: DELinearPace(fixed_demand=True, h=0.03, b=0.002, on_boost=1.0), "de": lambda: DECuSumStyle(h=0.05, b=0.002, on_boost=1.5)}
W = 1500; out = {k: [] for k in ARMS}; det = {k: [] for k in ARMS}
for rep in range(20):
    seed = P.BASE + 1000 * ti + rep; st0 = P.stream("c5b", "electricity:UP", seed, False); st, Lb = AR.prefix_stream(st0, seed)
    for nm, mk in ARMS.items():
        pol = Rec(mk()); r = run_monitor(st, pol, 0.10, engine="sr", delay=25, drain=True, record=True); L = np.array(pol.log); q = np.asarray(r.queried)[:len(st.disagree)]
        rows = []
        for w in range(0, 12000 // W):
            lo, hi = Lb + w * W, Lb + (w + 1) * W; m = (L[:, 0] >= lo) & (L[:, 0] < hi)
            rows.append((q[lo:hi].sum(), L[m, 1].mean() if m.any() else np.nan, L[m, 2].mean() if m.any() else np.nan, L[m, 3].mean() if m.any() else np.nan, L[m, 4].mean() if m.any() else np.nan, st.disagree[lo:hi].mean()))
        out[nm].append(rows); al = r.alarm; det[nm].append(-1 if al is None or al < Lb else al - Lb)
for nm in ARMS:
    a = np.nanmean(np.array(out[nm]), 0); d = np.array(det[nm]); print(f"\n{nm}: detect {np.mean(d >= 0):.2f}, median alarm index {np.median(d[d >= 0]) if (d >= 0).any() else float('nan'):.0f}")
    print("  natural-index window: labels bought | mean q | pause fraction | demand estimate | budget remaining | disagreement rate")
    for w, r in enumerate(a): print(f"  {w*W:5d}-{(w+1)*W:5d}: {r[0]:6.1f} | {r[1]:.3f} | {r[2]:.2f} | {r[3]:.3f} | {r[4]:.1f} | {r[5]:.3f}")
