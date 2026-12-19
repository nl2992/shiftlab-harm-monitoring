"""Analysis of the Phase 2 confirmatory run (docs/kdd_delay2_protocol.md addendum 1). Usage: CSV OUT.md"""
import sys
import numpy as np, pandas as pd
from scipy.stats import beta
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(0)
key = ["scenario", "harm", "onset", "delay", "budget", "rep"]
def piv(sub, col): return sub.pivot_table(index=key, columns="arm", values=col)
def boot(x, B=4000):
    x = np.asarray(x, float); i = rng.integers(0, len(x), (B, len(x))); m = x[i].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
def fmt(t): return f"{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]"
def cp_up(k, n, a=0.05): return 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
out = ["# Phase 2 confirmatory results (seeds 83,000,000+, drain=True, SR engine, family A, 400 reps/cell)", f"rows {len(d)}; budget violations (capped arms): {int(d.viol.sum())}", ""]
H = d[(d.scenario == "harmful_burst") & (d.harm == "strong")]
P = piv(H, "detected"); idx = P.index.to_frame()
out += ["## H-A: V2 minus comparator, harmful burst, strong, delays 25/100/200, pooled over onsets (paired)", "", "| budget | vs de | vs de_pa | vs v2_noburst |", "|---|---|---|---|"]
for r in (0.10, 0.20):
    m = (idx.budget == r) & idx.delay.isin([25, 100, 200]); p = P[m.values]
    out.append(f"| {r:.0%} | {fmt(boot(p.v2 - p.de))} | {fmt(boot(p.v2 - p.de_pa))} | {fmt(boot(p.v2 - p.v2_noburst))} |")
m = idx.budget.isin([0.10, 0.20]) & idx.delay.isin([25, 100, 200]); p = P[m.values]
a_de, a_pa = boot(p.v2 - p.de), boot(p.v2 - p.de_pa)
out += ["", f"Pooled (10% and 20%): V2-de {fmt(a_de)}; V2-de_pa {fmt(a_pa)}. H-A {'MET' if a_de[1] > 0 and a_pa[1] > 0 else 'NOT MET'} (needs both lower bounds > 0).", ""]
out += ["## H-B: delay 0 (same cells), V2 minus comparator (needs >= -0.05)", "", "| budget | vs de | vs de_pa |", "|---|---|---|"]
b_ok = True
for r in (0.10, 0.20):
    m = (idx.budget == r) & (idx.delay == 0); p = P[m.values]; x, y = boot(p.v2 - p.de), boot(p.v2 - p.de_pa); b_ok &= x[0] >= -0.05 and y[0] >= -0.05
    out.append(f"| {r:.0%} | {fmt(x)} | {fmt(y)} |")
out += ["", f"H-B {'MET' if b_ok else 'NOT MET'} (point estimates).", ""]
B = d[d.scenario == "benign_burst"]; Pe = piv(B, "exhausted"); ib = Pe.index.to_frame()
out += ["## H-C: benign-burst exhaustion, V2 minus comparator (hypothesis: negative; CI upper < 0)", "", "| budget | delays | vs de | vs de_pa | vs fixed_reserve |", "|---|---|---|---|---|"]
for r in (0.05, 0.10, 0.20):
    for ds in ([25, 100, 200], [0]):
        m = (ib.budget == r) & ib.delay.isin(ds); p = Pe[m.values]
        out.append(f"| {r:.0%} | {ds} | {fmt(boot(p.v2 - p.de))} | {fmt(boot(p.v2 - p.de_pa))} | {fmt(boot(p.v2 - p.fixed_reserve))} |")
m = (ib.budget == 0.10) & ib.delay.isin([25, 100, 200]); p = Pe[m.values]; c_de = boot(p.v2 - p.de)
out += ["", f"H-C (10%, delays 25/100/200, vs de): {fmt(c_de)} -> {'MET' if c_de[2] < 0 else 'NOT MET'}.", ""]
out += ["## H-E: burst trigger inert? v2_noburst minus v2 (equivalence margin +-0.05)", ""]
e_ok = True
for lab, P_, ix, sel in (("detection (harmful, 10/20%, delays 25-200)", P, idx, (idx.budget.isin([0.10, 0.20]) & idx.delay.isin([25, 100, 200])).values), ("benign exhaustion (10/20%, delays 25-200)", Pe, ib, (ib.budget.isin([0.10, 0.20]) & ib.delay.isin([25, 100, 200])).values)):
    p = P_[sel]; t = boot(p.v2_noburst - p.v2); ok = t[1] > -0.05 and t[2] < 0.05; e_ok &= ok; out.append(f"- {lab}: {fmt(t)} -> {'equivalent' if ok else 'not equivalent'}")
out += ["", f"H-E {'MET (burst trigger inert)' if e_ok else 'NOT MET'}.", ""]
out += ["## Validity (H-D)", "", f"Budget violations: {int(d.viol.sum())}.", "", "False alarms, stable_null and benign/harmful pre-onset, per arm (400 paths x 12 stable_null cells = 4800 paths per arm):", "", "| arm | stable_null false alarms | CP 95% upper |", "|---|---|---|"]
N = d[d.scenario == "stable_null"]
for a, g in N.groupby("arm"): k, n = int(g.false_alarm.sum()), len(g); out.append(f"| {a} | {k}/{n} | {cp_up(k, n):.4f} |")
out += ["", "## Pareto table (pooled): detection (harmful strong, delays 25-200, 10/20%) vs benign exhaustion (same budgets/delays) and actual spend", "", "| arm | detection | benign exhaustion | spend frac (harmful) | pending at stop (harmful, mean) | median lag (censored) |", "|---|---|---|---|---|---|"]
for a in ["de", "de_pa", "v2", "v2_noburst", "v2_nopause", "v2_pa", "fixed_reserve", "paced_gate", "full_feedback"]:
    h = H[(H.arm == a) & H.budget.isin([0.10, 0.20]) & H.delay.isin([25, 100, 200])]; b = B[(B.arm == a) & B.budget.isin([0.10, 0.20]) & B.delay.isin([25, 100, 200])]
    out.append(f"| {a} | {h.detected.mean():.3f} | {b.exhausted.mean():.3f} | {h.spent_frac.mean():.3f} | {h.pending.mean():.1f} | {h.lag.median():.0f} |")
out += ["", "## Detection by cell group (harmful strong, pooled over onsets), arms de / de_pa / v2 / fixed_reserve", "", "| budget | delay | de | de_pa | v2 | fixed_reserve | full_feedback |", "|---|---|---|---|---|---|---|"]
g = H.groupby(["budget", "delay", "arm"]).detected.mean().unstack("arm")
for (r, dl), row in g.iterrows(): out.append(f"| {r:.0%} | {dl} | {row.de:.3f} | {row.de_pa:.3f} | {row.v2:.3f} | {row.fixed_reserve:.3f} | {row.full_feedback:.3f} |")
T = d[d.scenario == "transient_harmful_burst"]; out += ["", "## Transient harmful burst (strong, onset .5), detection by arm", "", "| arm | detection (10/20%, delays 25-200) |", "|---|---|"]
for a, g2 in T[T.budget.isin([0.10, 0.20]) & T.delay.isin([25, 100, 200])].groupby("arm"): out.append(f"| {a} | {g2.detected.mean():.3f} |")
open(sys.argv[2], "w").write("\n".join(out) + "\n"); print("\n".join(out))
