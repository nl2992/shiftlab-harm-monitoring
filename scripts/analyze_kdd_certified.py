"""Protocol 26 analysis. Usage: certified.csv"""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); N, DELTA, QMIN, WS, GM, J = 2400, 0.05, 0.02, 100, 6.0, 2
print("rows", len(d), "violations", int(d.viol.sum()), "pre-onset alarms", d[d.scenario.isin(["benign_then_harm", "repeated_benign_then_harm", "harmful_burst"])].groupby("arm").pre_alarm.sum().to_dict())
def bound(Kt, t0, B, pimax, nf=0):  # floor charged only on nf floor-binding steps (nf = 0 in every path, docs/kdd_floor_raw.txt)
    Ks = np.asarray(Kt[:t0]); s = np.arange(t0); w = Ks / (N - s); piK = np.prod(1 - w); LK = w.sum()
    return (B * piK - np.sqrt(2 * (pimax * B * LK + QMIN * pimax ** 2 * nf) * np.log(1 / DELTA)) - (2 / 3) * pimax * np.log(1 / DELTA) - QMIN * pimax * nf) / B
def cert_bound(t0, bud, tar):
    K = np.ones(N)
    for j in range(J): K[max(t0 - (j + 1) * WS, 0): t0 - j * WS] = GM  # worst case: surges immediately before onset (smallest n - s)
    return bound(K, t0, bud * N * (1.0 if tar == "unit" else 1.5), 1.0 if tar == "unit" else 2.5)
ONSET = {"benign_then_harm": 1200, "repeated_benign_then_harm": None, "benign_burst": 1200}
print("H-C1 certified bounds (J=2, gamma_max=6, delta=0.05), onset 1200:")
for tar in ("unit", "variable"):
    print("  ", tar, {bud: round(cert_bound(1200, bud, tar), 3) for bud in (0.10, 0.20)}, "| K=1 reference", {bud: round(bound(np.ones(N), 1200, bud * N * (1.0 if tar == "unit" else 1.5), 1.0 if tar == "unit" else 2.5), 3) for bud in (0.10, 0.20)})
h = d[d.arm.isin(["hpp", "hpp_certified"])]
print("H-C2 share of unclipped pre-onset steps (>= w_s after a change point) with realised K_t > 1:")
for a in ("hpp", "hpp_certified"):
    g = h[h.arm == a]; print("  ", a, round(g.k_over1.sum() / max(g.k_steps.sum(), 1), 4), "of", int(g.k_steps.sum()), "steps;", "paths with any K>1:", round((g.k_over1 > 0).mean(), 3))
print("   R(t0)/B of hpp_certified: mean %.3f, 5th percentile %.3f; hpp: mean %.3f, 5th %.3f" % (h[h.arm == "hpp_certified"].rem_at_t0.mean(), h[h.arm == "hpp_certified"].rem_at_t0.quantile(.05), h[h.arm == "hpp"].rem_at_t0.mean(), h[h.arm == "hpp"].rem_at_t0.quantile(.05)))
def paired(g, col, a, b):
    p = g.pivot_table(index=["scenario", "tariffs", "budget", "rep"], columns="arm", values=col); x = (p[a] - p[b]).dropna().values; m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)
late = d[d.scenario.isin(["benign_then_harm", "repeated_benign_then_harm"])]; ex = d[(d.scenario == "benign_burst") & (d.budget == 0.10)]; sg = d[d.scenario == "harmful_burst"]
print("H-C3 later det cert - hpp %+.3f [%+.3f,%+.3f]; cert - de %+.3f [%+.3f,%+.3f]; exhaustion(10%%) cert - hpp %+.3f [%+.3f,%+.3f]; single cert - hpp %+.3f [%+.3f,%+.3f]" % (*paired(late, "detected", "hpp_certified", "hpp"), *paired(late, "detected", "hpp_certified", "de"), *paired(ex, "exhausted", "hpp_certified", "hpp"), *paired(sg, "detected", "hpp_certified", "hpp")))
print("levels later det", late.groupby("arm").detected.mean().round(3).to_dict(), "exh10", ex.groupby("arm").exhausted.mean().round(3).to_dict(), "single", sg.groupby("arm").detected.mean().round(3).to_dict())
for (tar, bud), g in d[d.scenario == "benign_then_harm"].groupby(["tariffs", "budget"]):
    c = cert_bound(1200, bud, tar); r = g[g.arm == "hpp_certified"].rem_at_t0
    print(f"   benign_then_harm {tar} {bud}: certified bound {c:+.3f}; hpp_certified R/B mean {r.mean():.3f} min {r.min():.3f}; paths below bound {(r < c).mean():.3f}")
