"""Analysis for docs/kdd_protocol3.md. Usage: multiep.csv [out.txt]. Gates exactly as frozen; effect sizes also reported against the roadmap's +5pp target (not a bar)."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
df = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def boot(x, B=10000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; i = rng.integers(0, len(x), (B, len(x))); m = x[i].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
def cp(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
key = ["family", "scenario", "harm", "onset", "delay", "budget", "rep"]
def W(sub, col): return sub.pivot_table(index=key, columns="arm", values=col)
def diff(sub, col, a="v2", b="de"):
    w = W(sub, col); return boot(w[a] - w[b])
def fmt(t): return f"{t[0]:+.4f} [{t[1]:+.4f},{t[2]:+.4f}]"
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
for fam in ("A", "C"):
    f = df[df.family == fam]
    if f.empty: continue
    P(f"\n## Family {fam}: rows {len(f)}, budget violations (capped arms) {int(f[f.arm != 'full_feedback'].viol.sum())}")
    core = f[f.scenario.isin(LATE) & (f.harm == "strong") & f.delay.isin([25, 100, 200]) & f.budget.isin([.1, .2])]
    t = diff(core, "detected"); tag = "H-M1" if fam == "A" else "H-M3"
    P(f"{tag} late-episode detection V2-de (pooled 3 scenarios, strong, d25/100/200, b10/20): {fmt(t)}  lower>0: {t[1] > 0}  | vs +5pp target: {t[0] >= .05}")
    for sc in LATE:
        P(f"   {sc}: " + fmt(diff(core[core.scenario == sc], "detected")))
    for dl in (25, 100, 200): P(f"   delay {dl}: " + fmt(diff(core[core.delay == dl], "detected")))
    t5 = diff(core, "rem_at_onset"); P(f"H-M5 remaining budget at onset V2-de: {fmt(t5)}  lower>0: {t5[1] > 0}")
    for col in ("loss", "rec300", "rec600"): P(f"   desc {col} V2-de: {fmt(diff(core, col))}")
    P(f"   desc survival at onset (1-exh_pre_onset) V2-de: {fmt(diff(core.assign(sv=1 - core.exh_pre_onset), 'sv'))}")
    P(f"   desc V2-fixed_reserve detection: {fmt(diff(core, 'detected', 'v2', 'fixed_reserve'))};  V2-v2_nopause: {fmt(diff(core, 'detected', 'v2', 'v2_nopause'))};  V2-de_pa: {fmt(diff(core, 'detected', 'v2', 'de_pa'))}")
    P(f"   desc delay 0 detection V2-de: {fmt(diff(f[f.scenario.isin(LATE) & (f.harm == 'strong') & (f.delay == 0) & f.budget.isin([.1,.2])], 'detected'))}; moderate harm: {fmt(diff(f[f.scenario.isin(LATE) & (f.harm == 'moderate') & f.delay.isin([25,100,200]) & f.budget.isin([.1,.2])], 'detected'))}")
    h = f[(f.scenario == "harm_recover_harm") & f.delay.isin([25, 100, 200])]
    if len(h): t2 = diff(h, "ep1"); P(f"H-M2 first-episode detection V2-de (harm_recover_harm, d25/100/200): {fmt(t2)}  lower>-0.03: {t2[1] > -0.03}")
    nl = f[f.scenario.isin(LATE)]
    for a, g in nl.groupby("arm"):
        if a in ("de", "v2"): k, n = int(g.pre_alarm.sum()), len(g); P(f"H-M4 pre-onset false alarm {a}: {k}/{n} CP upper {cp(k, n):.4f}  <=0.05: {cp(k, n) <= .05}")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_multiep_raw.txt", "w").write("\n".join(out) + "\n")
