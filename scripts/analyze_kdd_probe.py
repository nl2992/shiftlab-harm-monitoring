"""Protocol 24 analysis. Usage: probe_elec.csv probe_synth.csv"""
import sys, numpy as np, pandas as pd
e = pd.read_csv(sys.argv[1]); s = pd.read_csv(sys.argv[2]); rng = np.random.default_rng(1)
print("violations", int(e.viol.sum() + s.viol.sum()), "pre-onset alarms (synth later-episode):", s[s.scenario == "benign_then_harm"].groupby("arm").pre_alarm.sum().to_dict(), "elec pre-alarms", e.groupby("arm").pre_alarm.sum().to_dict())
def paired(p, a, b):
    x = (p[a] - p[b]).dropna().values; m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
p = e.pivot_table(index=["delay", "budget", "rep"], columns="arm", values="nat_alarm")
print("electricity-UP detection levels", {a: round(e[e.arm == a].nat_alarm.mean(), 3) for a in ("hpp", "hpp_probe", "de")}, "by cell:", e.pivot_table(index=["delay", "budget"], columns="arm", values="nat_alarm").round(2).to_dict("index"))
print("H-Q1 probe - de: %+.3f [%+.3f,%+.3f]; probe - hpp: %+.3f [%+.3f,%+.3f]" % (*paired(p, "hpp_probe", "de"), *paired(p, "hpp_probe", "hpp")))
for r in (1.0, 1.5):
    g = s[s.ratio == r]; late = g[g.scenario == "benign_then_harm"]; ex = g[g.scenario == "benign_burst"]
    pl = late.pivot_table(index=["family", "mech", "rep"], columns="arm", values="detected"); px = ex.pivot_table(index=["family", "mech", "rep"], columns="arm", values="exhausted")
    print(f"\nr={r}: later det levels {pl.mean().round(3).to_dict()}; exhaustion levels {px.mean().round(3).to_dict()}")
    print("  probe - hpp later det %+.3f [%+.3f,%+.3f]; probe - de later det %+.3f [%+.3f,%+.3f]; exhaustion probe - hpp %+.3f [%+.3f,%+.3f]; probe - de %+.3f [%+.3f,%+.3f]" % (*paired(pl, "hpp_probe", "hpp"), *paired(pl, "hpp_probe", "de"), *paired(px, "hpp_probe", "hpp"), *paired(px, "hpp_probe", "de")))
    for fam in "AC":
        a = pl.loc[fam]; b = px.loc[fam]; print(f"   family {fam}: later det {a.mean().round(3).to_dict()}; exh {b.mean().round(3).to_dict()}")
