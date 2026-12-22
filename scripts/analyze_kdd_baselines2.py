"""Protocol 11 analysis (docs/kdd_baselines2_protocol.md, amendments 1-2). Usage: eval.csv out.txt. Late detection pooled over 3 late scenarios x delays 25/100/200,
benign-burst exhaustion pooled over delays; paired bootstrap (4,000 resamples, seed 1) of each selected point against HPP at its best-J pick (max detection - exhaustion)."""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
d["rep"] = d.groupby(["family", "cfg", "scenario", "delay"]).cumcount(); out = []
def P(s): print(s); out.append(s)
def vec(f, c, late):
    g = d[(d.family == f) & (d.cfg == c) & (d.scenario.isin(LATE) if late else (d.scenario == "benign_burst"))]
    return g.set_index(["scenario", "delay", "rep"])["detected" if late else "exhausted"].sort_index()
pts = []
for (f, c), g in d.groupby(["family", "cfg"]):
    pts.append(dict(family=f, cfg=c, late=g[g.scenario.isin(LATE)].detected.mean(), exh=g[g.scenario == "benign_burst"].exhausted.mean(), viol=int(g.viol.sum()), pre=g[g.scenario.isin(LATE)].pre_alarm.mean(), params=g.params.iloc[0]))
Pt = pd.DataFrame(pts); Pt["J"] = Pt.late - Pt.exh
P("## Held-out frontier points (SR engine, family A, 10% budget, strong harm; 300 reps per cell)"); P(Pt.sort_values(["family", "exh"]).round(4).to_string(index=False))
P(f"\nbudget violations over all points: {int(Pt.viol.sum())}; pre-onset alarms: max {Pt.pre.max():.4f}")
h = Pt[Pt.family == "de_linpace"].sort_values("J").iloc[-1]; hf, hc = h.family, int(h.cfg)
P(f"\n## HPP reference = de_linpace cfg {hc} (best J {h.J:.3f}: late {h.late:.3f}, exh {h.exh:.3f})")
def ci(a, b, late, B=4000):
    x, y = vec(*a, late), vec(*b, late); assert x.index.equals(y.index); df = (x - y).values; n = len(df); m = df[rng.integers(0, n, (B, n))].mean(1)
    return df.mean(), *np.percentile(m, [2.5, 97.5])
P("arm point minus HPP: later detection [95% CI], exhaustion [95% CI]")
res = []
for r in Pt[~((Pt.family == "de_linpace") & (Pt.cfg == hc))].sort_values(["family", "cfg"]).itertuples():
    m1, l1, u1 = ci((r.family, int(r.cfg)), (hf, hc), True); m2, l2, u2 = ci((r.family, int(r.cfg)), (hf, hc), False)
    res.append((r.family, int(r.cfg), m1, l1, u1, m2, l2, u2)); P(f"  {r.family:14s} cfg {int(r.cfg):2d}: late {m1:+.3f} [{l1:+.3f},{u1:+.3f}]   exh {m2:+.3f} [{l2:+.3f},{u2:+.3f}]")
P("\n## Decision tree (roadmap P1.1; margin 0.03)")
def dominates(fam):
    return [(c, m1, m2) for f, c, m1, l1, u1, m2, l2, u2 in res if f == fam and l1 > 0 and u2 < 0 ]  # clearly better on both axes than HPP
def matches(fam):
    return [(c, round(m1, 3), round(m2, 3)) for f, c, m1, l1, u1, m2, l2, u2 in res if f == fam and l1 > -0.03 and u2 < 0.03]
for fam in ("pace_nopause", "forecast_pace", "risk_active"):
    sub = [x for x in res if x[0] == fam]
    P(f"  {fam}: strictly better than HPP on both axes: {dominates(fam) or 'none'}; within 0.03 of HPP on both axes: {matches(fam) or 'none'}")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
