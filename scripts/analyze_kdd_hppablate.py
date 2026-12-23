"""Protocol 20 analysis. Usage: hppablate.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms", d[d.scenario != "benign_burst"].groupby("arm").pre_alarm.sum().to_dict())
def paired(g, col, a, b):
    p = g.pivot_table(index=["scenario", "mech", "mean", "budget", "rep"], columns="arm", values=col); x = (p[a] - p[b]).dropna().values
    m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)
for fam in ("A", "C"):
    g = d[d.family == fam]; late = g[g.scenario == "benign_then_harm"]; ex = g[(g.scenario == "benign_burst") & (g.budget == 0.10)]; sg = g[g.scenario == "harmful_burst"]
    print(f"\nfamily {fam}")
    for arm in ("no_pause", "fixed_demand", "no_floor", "de"):
        print(f"  {arm:13s} - hpp: later det %+.3f [%+.3f,%+.3f] | exh10 %+.3f [%+.3f,%+.3f] | single %+.3f [%+.3f,%+.3f]" % (*paired(late, "detected", arm, "hpp")[:3], *paired(ex, "exhausted", arm, "hpp")[:3], *paired(sg, "detected", arm, "hpp")[:3]))
    print("  levels (later / exh10 / single):", {a: (round(late[late.arm == a].detected.mean(), 3), round(ex[ex.arm == a].exhausted.mean(), 3), round(sg[sg.arm == a].detected.mean(), 3)) for a in d.arm.unique()})
print("\nH-B1 (no_pause - hpp exhaustion lower bound >= 0.30) and H-B2 (hpp - fixed_demand later detection >= 0.03, lower bound > 0) as printed above (hpp - fixed_demand = minus the fixed_demand row).")
