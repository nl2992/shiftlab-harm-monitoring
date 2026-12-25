"""Protocol 32 analysis. Usage: p32.csv"""
import sys, numpy as np, pandas as pd
from scipy.stats import spearmanr
rng = np.random.default_rng(1)
d = pd.read_csv(sys.argv[1]); print("rows", len(d), "violations", int(d.viol.sum()))
d["bin"] = pd.cut(d.ratio, [-1e-9, 1e-9, 1, 2, 1e9], labels=["0", "(0,1]", "(1,2]", ">2"])
def ci(x):
    x = np.asarray(x); m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)
def pair(g, a, b, col="detected"):
    p = g.pivot_table(index=["family", "budget", "benign_len", "mech", "mean", "rep"], columns="arm", values=col); return (p[a] - p[b]).dropna().values
CONST = d[d.mech == "constant"]; RAND = d[d.mech != "constant"]
res = {}
print("\nPer bin, constant delays 25/100, later-episode detection (HPP-reserve | pending-reserve | HPP-DE):")
for fam in "AC":
    for b in ("0", "(0,1]", "(1,2]", ">2"):
        g = CONST[(CONST.family == fam) & (CONST["bin"] == b)]
        if len(g) == 0: print(f"  {fam} {b}: no streams"); continue
        r1 = ci(pair(g, "hpp", "fixed_reserve")); r2 = ci(pair(g, "hpp_pending", "fixed_reserve")); r3 = ci(pair(g, "hpp", "de")); res[(fam, b)] = r1
        print(f"  {fam} {b}: %+.3f [%+.3f,%+.3f] n=%d | %+.3f | %+.3f" % (*r1, r2[0], r3[0]))
print("\nPer bin, random delays (geometric/bursty mean 100): HPP-reserve | pending-reserve | pending-HPP")
rr = {}
for fam in "AC":
    for b in ("0", "(0,1]", "(1,2]", ">2"):
        g = RAND[(RAND.family == fam) & (RAND["bin"] == b)]
        if len(g) == 0: continue
        a = ci(pair(g, "hpp", "fixed_reserve")); p_ = ci(pair(g, "hpp_pending", "fixed_reserve")); q = ci(pair(g, "hpp_pending", "hpp")); rr[(fam, b)] = (p_, q)
        print(f"  {fam} {b}: %+.3f | %+.3f [%+.3f,%+.3f] | %+.3f [%+.3f,%+.3f] n=%d" % (a[0], *p_[:3], *q[:3], q[3]))
print("\nExhaustion by bin (const delays), arm means:", CONST.groupby(["bin", "arm"], observed=True).exhausted.mean().round(3).unstack().to_dict("index"))
# gates
ok = {}
for fam in "AC":
    hi = res.get((fam, ">2")); lo = res.get((fam, "(0,1]"))
    ok[(fam, "S1")] = hi is not None and hi[1] > 0
    ok[(fam, "S2")] = lo is not None and lo[0] < 0 and lo[1] < 0.05
    ok[(fam, "S4")] = (fam, ">2") in rr and rr[(fam, ">2")][1][1] > 0 and rr[(fam, ">2")][0][1] > 0
    n_hi = 0 if hi is None else hi[3]; print(f"{fam}: S1 {ok[(fam,'S1')]} (above-2 pairs {n_hi}{' UNDERPOWERED' if n_hi < 1500 else ''}) S2 {ok[(fam,'S2')]} S4 {ok[(fam,'S4')]}")
pp = CONST.pivot_table(index=["family", "budget", "benign_len", "mean", "rep"], columns="arm", values="detected"); pp["diff"] = pp.hpp - pp.fixed_reserve
rt = CONST[CONST.arm == "hpp"].groupby(["family", "budget", "benign_len", "mean", "rep"]).ratio.first()
cell = pd.concat([pp["diff"], rt], axis=1).groupby(level=["family", "budget", "benign_len", "mean"]).mean().reset_index()
rho = spearmanr(cell.ratio, cell["diff"])[0]; B = []
for _ in range(10000):
    s = cell.iloc[rng.integers(0, len(cell), len(cell))]; B.append(spearmanr(s.ratio, s["diff"])[0])
lo3 = np.nanpercentile(B, 2.5); ok["S3"] = lo3 > 0
print(f"S3 Spearman {rho:+.3f} lower {lo3:+.3f} over {len(cell)} cells -> {ok['S3']}")
pre = d.groupby("arm").pre_alarm.mean().round(4).to_dict(); s5 = d.viol.sum() == 0 and max(pre.values()) <= 0.01
print("S5 pre-onset alarm rates", pre, "violations", int(d.viol.sum()), "->", "MET" if s5 else "NOT MET")
rule = all(ok[(f, k)] for f in "AC" for k in ("S1", "S2")) and ok["S3"] and s5
print("SCOPE RULE (S1,S2,S3,S5 both families):", rule, "| delay term (S4):", all(ok[(f, "S4")] for f in "AC"))
