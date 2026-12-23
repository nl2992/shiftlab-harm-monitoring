"""Reconciliation of HPP's benign-burst exhaustion across protocols (ARIS round 7, todo 2). Reads archives only."""
import pandas as pd, numpy as np
R = "artifacts/kdd_raw/"; rows = []
h = pd.read_csv(R + "hpp.csv.gz"); g = h[(h.scenario == "benign_burst") & (h.arm == "hpp") & (h.budget == 0.10)]
for fam in "AC":
    for d in (25, 100, 200): x = g[(g.family == fam) & (g.delay == d)]; rows.append(("P4 (HPP confirmation)", fam, f"constant {d}", 0.10, len(x), x.exhausted.mean()))
r = pd.read_csv(R + "randdelay.csv.gz"); x0 = r[(r.scenario == "benign_burst") & (r.arm == "hpp") & (r.budget == 0.10) & (r.order == "prefix")]
for fam in "AC":
    for m, x in x0[x0.family == fam].groupby("mech"): rows.append(("P18 (random delays, event order)", fam, f"{m}", 0.10, len(x), x.exhausted.mean()))
a = pd.read_csv(R + "hppablate.csv.gz"); x1 = a[(a.scenario == "benign_burst") & (a.arm == "hpp") & (a.budget == 0.10)]
for fam in "AC":
    x = x1[(x1.family == fam)]; rows.append(("P20 (ablation, 4 delay specs pooled)", fam, "constant 25/100, geometric, tariff", 0.10, len(x), x.exhausted.mean()))
    for (m, mean), y in x.groupby(["mech", "mean"]): rows.append(("P20 (ablation)", fam, f"{m} {mean}", 0.10, len(y), y.exhausted.mean()))
c = pd.read_csv(R + "certified.csv.gz"); x = c[(c.scenario == "benign_burst") & (c.arm == "hpp") & (c.budget == 0.10)]
for t, y in x.groupby("tariffs"): rows.append(("P26 (certified envelope run)", "A", f"constant 25, {t} tariffs", 0.10, len(y), y.exhausted.mean()))
t = pd.DataFrame(rows, columns=["protocol", "family", "delays", "budget", "paths", "HPP exhaustion"]); t["HPP exhaustion"] = t["HPP exhaustion"].round(3)
print(t.to_string(index=False))
print("\nMean HPP exhaustion by delay at 10% (P4 + P20 constant): ")
print(t[t.delays.str.startswith("constant")].groupby(["delays"])["HPP exhaustion"].mean().round(3).to_dict())
