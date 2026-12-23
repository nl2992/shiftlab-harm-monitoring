"""Protocol 22 analysis. Usage: horizon.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms", d[d.scenario == "benign_then_harm"].groupby("arm").pre_alarm.sum().to_dict())
def paired(g, col, a, b):
    p = g.pivot_table(index="rep", columns="arm", values=col); x = (p[a] - p[b]).dropna().values; m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
for m in ("constant25", "constant100", "geometric25", "bursty25"):
    late = d[(d.scenario == "benign_then_harm") & (d.mech == m)]; ex = d[(d.scenario == "benign_burst") & (d.mech == m)]
    lv = {a: round(late[late.arm == a].detected.mean(), 3) for a in ("hpp_doubling", "hpp", "de")}; xv = {a: round(ex[ex.arm == a].exhausted.mean(), 3) for a in ("hpp_doubling", "hpp", "de")}
    print(f"{m:12s} later det {lv} | exhaustion {xv} | rem@onset doubling {late[late.arm=='hpp_doubling'].rem_at_onset.mean():.3f} hpp {late[late.arm=='hpp'].rem_at_onset.mean():.3f}")
    print("   doubling - DE later det %+.3f [%+.3f,%+.3f]; doubling - hpp %+.3f [%+.3f,%+.3f]; exhaustion doubling - DE %+.3f [%+.3f,%+.3f]" % (*paired(late, "detected", "hpp_doubling", "de"), *paired(late, "detected", "hpp_doubling", "hpp"), *paired(ex, "exhausted", "hpp_doubling", "de")))
