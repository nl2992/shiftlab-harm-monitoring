"""T11-T13 analysis (docs/kdd_baselines_protocol.md). Usage: eval.csv [out.txt]. Margins fixed in the protocol (0.03)."""
import sys, numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1]); out = []; M = 0.03
def P(s): print(s); out.append(s)
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
pts = []
for (fam, cfg), g in df.groupby(["family", "cfg"]):
    late = g[g.scenario.isin(LATE)].detected.mean(); exh = g[g.scenario == "benign_burst"].exhausted.mean()
    pts.append(dict(family=fam, cfg=cfg, late=late, exh=exh, viol=int(g.viol.sum()), pre=g[g.scenario.isin(LATE)].pre_alarm.mean(), params=g.params.iloc[0]))
P_ = pd.DataFrame(pts); P("## Held-out frontier points (late detection pooled over 3 late scenarios x delays 25/100/200; benign exhaustion pooled over delays)")
P(P_.sort_values(["family", "exh"]).round(4).to_string(index=False)); P(f"\nbudget violations over all points: {int(P_.viol.sum())}")
V = P_[P_.family == "v2"]
def better_both(a, b): return (a.late >= b.late + M) and (a.exh <= b.exh - M)  # a is 0.03-better than b on both axes
def weak_dom(v, o): return (v.late >= o.late - M) and (v.exh <= o.exh + M) and ((v.late > o.late + M) or (v.exh < o.exh - M))
P("\n## H-B1: is V2 0.03-dominated by any other family's selected point?")
for fam, g in P_[P_.family != "v2"].groupby("family"):
    dom = [(o.cfg, round(o.late, 3), round(o.exh, 3)) for o in g.itertuples() if all(better_both(o, v) for v in V.itertuples())]
    P(f"  {fam}: points 0.03-better than every V2 point on both axes: {dom if dom else 'none'}")
P("\n## H-B2: families all of whose selected points are weakly dominated by a V2 point (margin 0.03)")
n = 0
for fam, g in P_[P_.family != "v2"].groupby("family"):
    ok = all(any(weak_dom(v, o) for v in V.itertuples()) for o in g.itertuples()); n += ok; P(f"  {fam}: {ok}")
P(f"  count: {n} of {P_[P_.family != 'v2'].family.nunique()} other families")
P("\n## H-B3: V2 vs v2_noburst, best-J point of each")
J = P_.assign(J=P_.late - P_.exh); bv = J[J.family == "v2"].sort_values("J").iloc[-1]; bn = J[J.family == "v2_noburst"].sort_values("J").iloc[-1]
eq = abs(bv.late - bn.late) <= M and abs(bv.exh - bn.exh) <= M; P(f"  v2 best-J ({bv.late:.3f}, {bv.exh:.3f}); v2_noburst best-J ({bn.late:.3f}, {bn.exh:.3f}); equivalent within 0.03: {eq}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_baselines_raw.txt", "w").write("\n".join(out) + "\n")
