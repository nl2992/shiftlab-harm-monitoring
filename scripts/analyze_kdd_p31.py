"""Protocol 31 analysis. Usage: p31.csv  (head-to-head) ; companion: analyze_kdd_p31.py --cluster p30_tasks.csv p28_rep.csv.gz p29_tasks.csv.gz"""
import sys, numpy as np, pandas as pd
rng = np.random.default_rng(1)
def ci(x):
    x = np.asarray(x); m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
if len(sys.argv) > 1 and sys.argv[1] == "--cluster":
    n30 = pd.read_csv(sys.argv[2]); old = pd.concat([pd.read_csv(sys.argv[3]), pd.read_csv(sys.argv[4])], ignore_index=True)
    for d in (n30, old): d["arm"] = d.arm.str.replace("@sr", "")
    if "utype" not in n30: n30["utype"] = "OW"
    WEST = {"AVA", "BPAT", "CHPD", "DOPD", "NWMT", "PACE", "PACW", "SCL"}; TEXAS = {"ERCO", "TEX"}
    def cl(t):
        ds, nm = t.split(":")[0], t.split(":")[1]
        if ds in ("eia30", "eia"): return "West" if nm in WEST else ("Texas" if nm in TEXAS else "East")
        return ds
    def pt(d, a, b):
        p = d[d.arm.isin([a, b])].pivot_table(index=["task", "utype", "delay", "budget", "rep"], columns="arm", values="nat_alarm"); return (p[a] - p[b]).dropna().groupby(level="task").mean()
    for a, b in (("hpp", "de_cusum"), ("hpp", "fixed_reserve")):
        for nm, v in (("18 EIA regions", pt(n30, a, b)), ("pooled 31", pd.concat([pt(n30, a, b), pt(old, a, b)]))):
            c = np.array([cl(t) for t in v.index]); u = np.unique(c); x = v.values
            B = []
            for _ in range(10000):
                k = rng.choice(u, len(u)); B.append(np.mean(np.concatenate([x[c == g] for g in k])))
            print(f"{a}-{b} {nm}: mean {x.mean():+.3f}; interconnection-clustered [{np.percentile(B,2.5):+.3f},{np.percentile(B,97.5):+.3f}] over {len(u)} clusters {dict(zip(*np.unique(c, return_counts=True)))}")
            if nm == "18 EIA regions":
                for g in u:
                    print(f"   leave out {g}: {x[c != g].mean():+.3f} (n={int((c != g).sum())})")
    sys.exit()
d = pd.read_csv(sys.argv[1]); print("rows", len(d), "violations", int(d.viol.sum()))
def paired(g, col, a, b):
    p = g.pivot_table(index=["scenario", "mech", "mean", "budget", "order", "rep"], columns="arm", values=col); return ci((p[a] - p[b]).dropna().values)
res = {}
for order in ("prefix", "reveal"):
    print(f"\n=== {'EVENT' if order == 'prefix' else 'REVEAL'} order (primary = event)")
    for fam in "AC":
        g = d[(d.family == fam) & (d.order == order)]; L = g[g.scenario == "benign_then_harm"]; S = g[g.scenario == "harmful_burst"]; E = g[(g.scenario == "benign_burst") & (g.budget == 0.10)]
        for key, gg, col, a, b in (("P1 later pending-reserve", L, "detected", "hpp_pending", "fixed_reserve"), ("P2 single pending-reserve", S, "detected", "hpp_pending", "fixed_reserve"),
                                   ("P3 exh10 pending-reserve", E, "exhausted", "hpp_pending", "fixed_reserve"), ("P4 later pending-de", L, "detected", "hpp_pending", "de"),
                                   ("rep later hpp-reserve", L, "detected", "hpp", "fixed_reserve"), ("rep single hpp-reserve", S, "detected", "hpp", "fixed_reserve"), ("later hpp-de", L, "detected", "hpp", "de"),
                                   ("later pending-hpp", L, "detected", "hpp_pending", "hpp"), ("single pending-de", S, "detected", "hpp_pending", "de")):
            r = paired(gg, col, a, b); res[(order, fam, key)] = r; print(f"{fam} {key}: %+.4f [%+.4f,%+.4f]" % r)
        print(f"   {fam} arm means: " + "; ".join(f"{a} later {L[L.arm==a].detected.mean():.3f} single {S[S.arm==a].detected.mean():.3f} exh10 {E[E.arm==a].exhausted.mean():.3f}" for a in ("hpp", "hpp_pending", "de", "fixed_reserve")))
print("\nPer cell, event order, later-episode detection (hpp_pending - reserve | pending - de):")
for fam in "AC":
    for m in ("geometric", "bursty", "tariff"):
        for mean in (25, 100):
            g = d[(d.order == "prefix") & (d.family == fam) & (d.scenario == "benign_then_harm") & (d.mech == m) & (d["mean"] == mean)]
            print(f"  {fam} {m} {mean}: %+.3f | %+.3f" % (paired(g, "detected", "hpp_pending", "fixed_reserve")[0], paired(g, "detected", "hpp_pending", "de")[0]))
print("\nGates (event order, both families):")
ok = {}
for fam in "AC":
    g = d[(d.family == fam) & (d.order == "prefix")]; E = g[(g.scenario == "benign_burst") & (g.budget == 0.10)]
    pe = E[(E.arm == "hpp_pending") & (E.mech == "tariff") & (E["mean"] == 25)].exhausted.mean()
    L = g[(g.scenario == "benign_then_harm") & (g["mean"] == 100) & (g.mech == "geometric")]; p = L.pivot_table(index=["budget", "rep"], columns="arm", values="detected"); g100 = (p.hpp_pending - p.de).mean()
    ok[(fam, "P1")] = res[("prefix", fam, "P1 later pending-reserve")][1] > 0
    ok[(fam, "P2")] = res[("prefix", fam, "P2 single pending-reserve")][1] > -0.03
    ok[(fam, "P3")] = res[("prefix", fam, "P3 exh10 pending-reserve")][2] < 0 and pe <= 0.15
    ok[(fam, "P4")] = res[("prefix", fam, "P4 later pending-de")][1] > 0 and g100 > 0
    print(f"{fam}: P1 {ok[(fam,'P1')]} P2 {ok[(fam,'P2')]} P3 {ok[(fam,'P3')]} (pending exh tariff-25 {pe:.3f}) P4 {ok[(fam,'P4')]} (geo-100 pending-de {g100:+.3f})")
pre = d[d.scenario.isin(["benign_then_harm", "harmful_burst", "harm_recover_harm"])].groupby("arm").pre_alarm.sum().to_dict()
print("P5 pre-onset alarms", pre, "violations", int(d.viol.sum()), "->", "MET" if d.viol.sum() == 0 and sum(pre.values()) == 0 else "NOT MET")
print("PROMOTE two-mode framing:", all(ok.values()) and d.viol.sum() == 0 and sum(pre.values()) == 0)
