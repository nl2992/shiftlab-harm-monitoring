"""Protocol 33 analysis. Usage: p33.csv"""
import sys, numpy as np, pandas as pd
from scipy.stats import spearmanr
rng = np.random.default_rng(1)
d = pd.read_csv(sys.argv[1]); print("rows", len(d), "tasks", d.task.nunique(), "violations", int(d.viol.sum()))
def tdiff(g, a, b, col="nat_alarm"):
    p = g.pivot_table(index=["task", "delay", "rep"], columns="arm", values=col); return (p[a] - p[b]).dropna().groupby(level="task").mean()
def ci(v):
    x = np.asarray(v); m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x), int((x > 0).sum())
cells = d[["budget", "m"]].drop_duplicates().sort_values(["budget", "m"]).values
print("\nPer cell (budget, m): HPP-reserve | HPP-DE | pending-reserve  (task-level mean over delays; [95% CI] for HPP-reserve)")
res = {}
for b, m in cells:
    g = d[(d.budget == b) & (d.m == m)]; r = ci(tdiff(g, "hpp", "fixed_reserve")); res[(b, m)] = r
    print(f"  b={b:.2f} m={m}: %+.3f [%+.3f,%+.3f] n=%d up %d | %+.3f | %+.3f" % (*r, tdiff(g, "hpp", "de_cusum").mean(), tdiff(g, "hpp_pending", "fixed_reserve").mean()))
hi = d[((d.budget == 0.05) & d.m.isin([2, 4])) | ((d.budget == 0.10) & (d.m == 2))]
r1 = ci(tdiff(hi, "hpp", "fixed_reserve")); print("\nH-R1 pooled high demand (b5%% m2,m4; b10%% m2): %+.3f [%+.3f,%+.3f] n=%d up %d" % r1)
for nm, g in (("P15-set 17", hi[hi.src != "p30"]), ("EIA 18", hi[hi.src == "p30"])):
    print(f"   {nm}: %+.3f [%+.3f,%+.3f] n=%d up %d" % ci(tdiff(g, "hpp", "fixed_reserve")), "| HPP-DE %+.3f" % tdiff(g, "hpp", "de_cusum").mean())
r2 = res[(0.20, 0.5)]; print("H-R2 b=20%% m=0.5 HPP-reserve point: %+.3f" % r2[0])
ok3 = True
for b, lo_m, hi_m in ((0.05, 0.5, 4), (0.10, 0.5, 2)):
    g = d[(d.budget == b) & d.m.isin([lo_m, hi_m])]; p = g.pivot_table(index=["task", "delay", "rep"], columns=["arm", "m"], values="nat_alarm")
    dd = ((p[("hpp", hi_m)] - p[("fixed_reserve", hi_m)]) - (p[("hpp", lo_m)] - p[("fixed_reserve", lo_m)])).dropna().groupby(level="task").mean(); r = ci(dd)
    ok3 &= r[1] > 0; print(f"H-R3 dose within budget {b:.2f} (m {hi_m} minus m {lo_m}): %+.3f [%+.3f,%+.3f] n=%d up %d" % r)
pre = d.groupby("arm").pre_alarm.mean().round(4).to_dict(); s4 = d.viol.sum() == 0 and max(pre.values()) <= 0.01
print("H-R4 pre-onset alarm rates", pre, "violations", int(d.viol.sum()), "->", "MET" if s4 else "NOT MET")
print("\nGates: H-R1 %s | H-R2 %s | H-R3 %s | H-R4 %s" % (r1[1] > 0 and r1[3] >= 30, r2[0] < 0, ok3, s4))
print("PROMOTE real-stream rule statement:", bool(r1[1] > 0 and r1[3] >= 30 and r2[0] < 0 and ok3 and s4))
rem = d[(d.budget == 0.05) & (d.m == 2)].pivot_table(index=["task", "delay", "rep"], columns="arm", values="rem_at_prefix_end")
print("budget left at the change, b=5%% m=2: HPP-reserve %+.3f, HPP-DE %+.3f" % ((rem.hpp - rem.fixed_reserve).mean(), (rem.hpp - rem.de_cusum).mean()))
