"""Protocol 12 Parts B and C analysis (docs/kdd_robust_protocol.md amendment 3). Usage: calib.csv power.csv out.txt."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
c = pd.read_csv(sys.argv[1]); p = pd.read_csv(sys.argv[2]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
P(f"## Part B: hpp boundary-null ever-alarm rate (boundary_burst, excess exactly eps); rows {len(c)}; budget violations {int(c.violation.sum())}")
P("family mech r order | alarms/paths  rate  CP upper(95%)  gate(<=0.05; covered mechanisms)")
gate_ok = True
for (fam, mech, r, order), g in c.groupby(["family", "mech", "r", "order"], sort=False):
    k, n = int(g.alarm.sum()), len(g); ub = cp(k, n); covered = fam in ("C", "A") and mech in ("constant", "geometric", "bursty", "tariff")
    ok = (ub <= 0.05) if covered else None; gate_ok &= (ok is not False)
    P(f"{fam} {mech:9s} {r:.2f} {order:7s} | {k}/{n} {k/n:.4f} {ub:.4f} {'pass' if ok else ('FAIL' if ok is False else 'stress (no gate)')}")
P(f"Part B gate on covered mechanisms: {'MET' if gate_ok else 'NOT MET'}")
def boot(x, B=4000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
f = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f},{t[2]:+.3f}]"
P(f"\n## Part C: detection under random delays; rows {len(p)}; budget violations {int(p.viol.sum())}; pre-onset alarm rate hpp {p[p.arm=='hpp'].pre_alarm.mean():.4f} de {p[p.arm=='de'].pre_alarm.mean():.4f}")
P("scenario mech budget order | hpp det, de det | hpp - de [95% CI] (paired)")
for (sc, m, b, o), g in p.groupby(["scenario", "mech", "budget", "order"], sort=False):
    w = g.pivot_table(index="rep", columns="arm", values="detected"); P(f"{sc:17s} {m:9s} {b:.2f} {o:7s} | {w.hpp.mean():.3f}, {w.de.mean():.3f} | {f(boot(w.hpp - w.de))}")
P("\n## Order effect (reveal minus event/prefix order), pooled over mechanisms except outcome")
q = p[p.mech != "outcome"]
for sc in q.scenario.unique():
    for a in ("hpp", "de"):
        w = q[(q.scenario == sc) & (q.arm == a)].pivot_table(index=["mech", "budget", "rep"], columns="order", values="detected"); P(f"{sc:17s} {a:3s}: reveal {w.reveal.mean():.3f}, prefix {w.prefix.mean():.3f}, diff {f(boot(w.reveal - w.prefix))}")
P("\n## Pooled hpp - de (mechanisms geometric/bursty/tariff, both orders, both budgets)")
for sc in q.scenario.unique():
    w = q[q.scenario == sc].pivot_table(index=["mech", "budget", "order", "rep"], columns="arm", values="detected"); P(f"{sc:17s}: {f(boot(w.hpp - w.de))}")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
