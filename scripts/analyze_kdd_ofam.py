"""Protocol 16 analysis. Usage: ofam.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "violations", int(d.viol.sum()))
def paired(sc, col, a="hpp", b="de", budget=None):
    g = d[d.scenario.isin(sc)]
    if budget is not None: g = g[g.budget == budget]
    p = g.pivot_table(index=["scenario", "delay", "budget", "rep"], columns="arm", values=col)
    x = (p[a] - p[b]).dropna().values; idx = rng.integers(0, len(x), (10000, len(x)))
    m = x[idx].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)
late = ("benign_then_harm", "repeated_benign_then_harm", "benign_then_silent")
for b in ("de", "fixed_reserve"):
    print(f"H-O1 later-episode detection hpp - {b}: %+.4f [%+.4f,%+.4f] n=%d" % paired(late, "detected", "hpp", b))
print("H-O2 benign-burst exhaustion @10%% hpp - de: %+.4f [%+.4f,%+.4f] n=%d" % paired(("benign_burst",), "exhausted", budget=0.10))
print("H-O2b exhaustion @20%%: %+.4f [%+.4f,%+.4f] n=%d" % paired(("benign_burst",), "exhausted", budget=0.20))
print("H-O3 single-episode detection (harmful_burst) hpp - de: %+.4f [%+.4f,%+.4f] n=%d" % paired(("harmful_burst",), "detected"))
print("remaining budget at onset hpp - de (later scenarios): %+.4f [%+.4f,%+.4f] n=%d" % paired(late, "rem_at_onset"))
for a in d.arm.unique():
    g = d[d.arm == a]
    print(a, "later det %.3f" % g[g.scenario.isin(late)].detected.mean(), "exh %.3f" % g[(g.scenario == "benign_burst") & (g.budget == 0.10)].exhausted.mean(),
          "single %.3f" % g[g.scenario == "harmful_burst"].detected.mean(), "rem@onset %.3f" % g[g.scenario.isin(late)].rem_at_onset.mean(),
          "pre-onset alarms later %d/%d" % (g[g.scenario.isin(late)].pre_alarm.sum(), len(g[g.scenario.isin(late)])), "null alarms %d/%d" % (g[g.scenario == "stable_null"].pre_alarm.sum(), len(g[g.scenario == "stable_null"])))
print("per-delay later det hpp-de:"); 
for dl in (60, 250, 500):
    g = d[d.delay == dl]; p = g[g.scenario.isin(late)].pivot_table(index=["scenario", "budget", "rep"], columns="arm", values="detected"); print(dl, "%+.3f" % (p.hpp - p.de).mean())
