"""T20: compare Proposition 8 (docs/kdd_theory.md) and the preserved-budget mechanism with measured outcomes. Usage: multiep.csv [out.txt]."""
import sys, numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1]); out = []
def P(s): print(s); out.append(s)
n, delta = 2400, 0.05
core = df[(df.family == "A") & (df.harm == "strong") & df.scenario.isin(["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]) & df.arm.isin(["v2", "de"])]
# U04: the probability floor adds q_min * pimax^2 * t0 to the Freedman variance
def bound(t0, K, B=240.0, pimax=1.0, qmin=0.02):  # B = budget * n (unit prices in family A)
    L = sum(1 / (n - s) for s in range(t0)); piK = np.prod([1 - K / (n - s) for s in range(t0)])
    return (B * piK - np.sqrt(2 * (K * pimax * B * L + qmin * pimax ** 2 * t0) * np.log(1 / delta)) - (2 / 3) * pimax * np.log(1 / delta) - qmin * pimax * t0) / B
P("## Proposition 8 vs measured remaining budget at onset (fraction of budget; family A, strong harm)")
P("onset  delay  budget  arm   mean_rem  q05_rem   bound(K=1)  bound(K=2)  frac_below_bound(K=1)")
for (o, dl, b, a), g in core.groupby(["onset", "delay", "budget", "arm"]):
    r = g.rem_at_onset.dropna(); t0 = int(round(o * n)); Bv = b * n; b1 = bound(t0, 1.0, Bv)
    P(f"{o:.2f}  {dl:5d}  {b:.2f}   {a:3s}   {r.mean():.3f}     {r.quantile(.05):.3f}     {b1:+.3f}      {bound(t0, 2.0, Bv):+.3f}     {(r < b1).mean():.4f}")
P("\n## Advantage (V2 - de late-episode detection) against mechanism drivers")
w = core.pivot_table(index=["scenario", "onset", "delay", "budget", "rep"], columns="arm", values=["detected", "rem_at_onset"]); w.columns = ["_".join(c) for c in w.columns]
w["adv"] = w.detected_v2 - w.detected_de; w["rem_gain"] = w.rem_at_onset_v2 - w.rem_at_onset_de
for key, lab in (("delay", "delay"), ("budget", "budget"), ("onset", "onset (horizon proxy)"), ("scenario", "scenario / number of benign episodes")):
    g = w.groupby(level=key)[["adv", "rem_gain"]].mean(); P(f"by {lab}:\n" + g.round(4).to_string())
c = w.groupby(level=["scenario", "onset", "delay", "budget"])[["adv", "rem_gain"]].mean()
P(f"\ncell-level correlation between remaining-budget gain and detection advantage: {c.corr().iloc[0, 1]:+.3f} over {len(c)} cells")
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_theory_emp_raw.txt", "w").write("\n".join(out) + "\n")
