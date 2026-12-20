"""U14: two-episode detection frontier for label-oblivious schedules (docs/kdd_frontier_theory.md). Writes docs/kdd_frontier_raw.txt.
Exact oracle (known onsets, randomised LRT at level alpha) with m labels in the early window and N-m in the late window; plus the measured (first, second episode) detection of hpp, de, v2 on harm_recover_harm."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import kdd_delay_bounds as K
out = []
def P(s): print(s); out.append(s)
pw = lambda m: float(K.oracle_power(int(m)))
N = 240
P(f"## Oracle frontier, strong harm, rho 0.41, cap N = {N}, alpha 0.05 (exact randomised LRT; power of the early and the late episode when m and N-m labels reach them)")
P("m_early  p_early  p_late   min(p)")
best = (0, 0)
for m in (0, 15, 30, 45, 60, 90, 120, 150, 180, 195, 210, 225, 240):
    a, b = pw(m), pw(N - m); P(f"{m:7d}  {a:.3f}    {b:.3f}    {min(a, b):.3f}")
mm = max(range(0, N + 1), key=lambda m: min(pw(m), pw(N - m))); P(f"best equal-protection split: m = {mm}, min power {min(pw(mm), pw(N - mm)):.3f}")
n90 = next(m for m in range(0, 2000) if pw(m) >= 0.9); n80 = next(m for m in range(0, 2000) if pw(m) >= 0.8); n50 = next(m for m in range(0, 2000) if pw(m) >= 0.5)
P(f"labels for power 0.5 / 0.8 / 0.9: {n50} / {n80} / {n90}; both episodes at 0.9 need N >= {2 * n90} (cap here {N})")
d = pd.read_csv("artifacts/kdd_raw/hpp.csv.gz"); h = d[(d.scenario == "harm_recover_harm") & d.delay.isin([25, 100, 200]) & d.budget.isin([.1, .2])]
P("\n## Measured, harm_recover_harm (delays 25/100/200, budgets 10%/20%): first-episode detection and eventual detection (either episode)")
for fam in ("A", "C"):
    for a, g in h[h.family == fam].groupby("arm"): P(f"family {fam} {a:14s} first-episode {g.ep1.mean():.3f}  eventual {g.detected.mean():.3f}  exhaustion {g.exhausted.mean():.3f}")
open("docs/kdd_frontier_raw.txt", "w").write("\n".join(out) + "\n")
