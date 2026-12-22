"""Paired bootstrap CIs for selected frontier comparisons (docs/kdd_baselines_protocol.md). Usage: eval.csv out.txt. Rows of the same (scenario, delay, replicate) share a seed across configurations."""
import sys, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
d["rep"] = d.groupby(["family", "cfg", "scenario", "delay"]).cumcount()
def vec(f, c, late):
    g = d[(d.family == f) & (d.cfg == c) & (d.scenario.isin(LATE) if late else (d.scenario == "benign_burst"))]
    return g.set_index(["scenario", "delay", "rep"])["detected" if late else "exhausted"].sort_index()
def ci(a, b, late, B=4000):
    x, y = vec(*a, late), vec(*b, late); assert x.index.is_unique and x.index.equals(y.index); df = (x - y).values; n = len(df)
    bs = rng.integers(0, n, (B, n)); m = df[bs].mean(1); return df.mean(), *np.percentile(m, [2.5, 97.5]), n
pairs = [(("de_linpace", 3), ("v2", 0), "de_linpace cfg3 - v2 cfg0 (v2 best-J)"), (("de_linpace", 3), ("v2", 1), "de_linpace cfg3 - v2 cfg1 (v2 max-late)"),
         (("v2_noburst", 0), ("v2", 0), "v2_noburst cfg0 - v2 cfg0"), (("v2_noburst", 1), ("v2", 1), "v2_noburst cfg1 - v2 cfg1"), (("de", 4), ("v2", 1), "de cfg4 - v2 cfg1"),
         (("de_linpace", 6), ("v2", 0), "de_linpace cfg6 - v2 cfg0"), (("paced_gate", 0), ("v2", 0), "paced_gate - v2 cfg0"), (("fixed_reserve", 10), ("v2", 1), "fixed_reserve cfg10 - v2 cfg1")]
out = []
for a, b, l in pairs:
    m1, l1, h1, n1 = ci(a, b, True); m2, l2, h2, n2 = ci(a, b, False); out.append(f"{l}: late {m1:+.3f} [{l1:+.3f},{h1:+.3f}] (n={n1})  exhaustion {m2:+.3f} [{l2:+.3f},{h2:+.3f}] (n={n2})")
print("\n".join(out)); open(sys.argv[2], "w").write("\n".join(out) + "\n")
