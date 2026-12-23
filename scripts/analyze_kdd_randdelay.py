"""Protocol 18 analysis. Usage: randdelay.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "violations", int(d.viol.sum()))
def paired(g, col, a="hpp", b="de"):
    p = g.pivot_table(index=["scenario", "mech", "mean", "budget", "order", "rep"], columns="arm", values=col); x = (p[a] - p[b]).dropna().values
    m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)
def line(tag, g, col, **kw): print(f"{tag}: %+.4f [%+.4f,%+.4f] n=%d" % paired(g, col, **kw))
for order in ("prefix", "reveal"):
    print(f"\n=== {'EVENT' if order == 'prefix' else 'REVEAL'} order (primary = event)")
    for fam in "AC":
        g = d[(d.family == fam) & (d.order == order)]
        line(f"H-D1 {fam} later-episode detection hpp-de", g[g.scenario == "benign_then_harm"], "detected")
        line(f"H-D2 {fam} single-episode detection hpp-de", g[g.scenario == "harmful_burst"], "detected")
        g1 = g[g.scenario == "harm_recover_harm"].copy(); g1["ep1d"] = g1.ep1; line(f"H-D3 {fam} first-episode detection hpp-de", g1, "ep1d")
        line(f"H-D4 {fam} benign exhaustion 10pct hpp-de", g[(g.scenario == "benign_burst") & (g.budget == 0.10)], "exhausted")
        for a in ("hpp", "de", "fixed_reserve"):
            h = g[g.arm == a]; print(f"   {a}: later {h[h.scenario=='benign_then_harm'].detected.mean():.3f} single {h[h.scenario=='harmful_burst'].detected.mean():.3f} exh10 {h[(h.scenario=='benign_burst')&(h.budget==0.10)].exhausted.mean():.3f}")
print("\nH-D5 pre-onset alarms (later/single scenarios):", d[d.scenario.isin(["benign_then_harm", "harmful_burst", "harm_recover_harm"])].groupby("arm").pre_alarm.sum().to_dict(), "violations", int(d.viol.sum()))
print("\nPer mechanism, event order, later-episode hpp-de:")
for m in ("geometric", "bursty", "tariff"):
    for mean in (25, 100):
        g = d[(d.order == "prefix") & (d.scenario == "benign_then_harm") & (d.mech == m) & (d["mean"] == mean)]; line(f"  {m} mean {mean}", g, "detected")
