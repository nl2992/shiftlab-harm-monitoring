import numpy as np, pandas as pd
from scipy.stats import beta
rng = np.random.default_rng(20261221); d = pd.read_csv("outputs/kdd_val/expc3_part3.csv"); c = pd.read_csv("outputs/kdd_val/expc3_calib.csv")
out = ["# V4n results (protocol kdd_expc2_protocol.md amendment A5; seeds 79,500,000+; 200 reps/cell; family A; strong harm)", "", f"Budget violations: {int(d.viol.sum())} / {len(d)} rows.", ""]
def mat(arm, sc, corr, col): g = d[(d.arm == arm) & (d.scenario == sc) & (d["corr"] == corr)].sort_values(["budget", "rep"]); return g[col].to_numpy().reshape(-1, 200)
def paired(a, b, sc, corr, col="detected"):
    A, B = mat(a, sc, corr, col), mat(b, sc, corr, col); idx = rng.integers(0, 200, (2000, 200)); df = np.array([A[:, i].mean() - B[:, i].mean() for i in idx]); return A.mean() - B.mean(), *np.percentile(df, [2.5, 97.5])
for sc, col, t in (("harmful_burst", "detected", "Detection, harmful burst (5/10/20% | mean)"), ("silent_deterioration", "detected", "Detection, silent deterioration"), ("benign_burst", "exhausted", "Budget exhausted, benign burst")):
    out += [f"## {t}", "", "| arm | corr 0 | corr 0.5 | corr 0.7 |", "|---|---|---|---|"]
    for a in ("v4n@sr", "v2@sr", "de_cusum@mix"): out.append(f"| {a} | " + " | ".join(" / ".join(f"{v:.2f}" for v in mat(a, sc, cc, col).mean(1)) + f" | {mat(a, sc, cc, col).mean():.3f}".replace(" | ", " | mean ") for cc in (0.0, 0.5, 0.7)) + " |")
    out.append("")
out += ["## Gates (A5)", ""]
for cc in (0.5, 0.7):
    dd, lo, hi = paired("v4n@sr", "v2@sr", "harmful_burst", cc); out.append(f"- H-V4a corr {cc}: V4n - V2 {dd:+.3f} [{lo:+.3f}, {hi:+.3f}] need >= +0.10 and lower bound > 0 -> {'MET' if dd >= .1 and lo > 0 else 'NOT MET'}")
dd, lo, hi = paired("v4n@sr", "v2@sr", "harmful_burst", 0.0); out.append(f"- H-V4b corr 0: V4n - V2 {dd:+.3f} [{lo:+.3f}, {hi:+.3f}] need lower bound > -0.05 -> {'MET' if lo > -.05 else 'NOT MET'}")
for cc in (0.0, 0.5, 0.7): x = paired("v4n@sr", "de_cusum@mix", "harmful_burst", cc); out.append(f"- (no gate) corr {cc}: V4n - de_cusum@mix {x[0]:+.3f} [{x[1]:+.3f}, {x[2]:+.3f}]")
out += ["", "## Calibration of V4n (boundary burst, 3000 paths, simultaneous CP upper over 4 cells)", "", "| corr | budget | alarms | rate | CP upper | violations |", "|---|---|---|---|---|---|"]
for (cc, b), g in c.groupby(["corr", "budget"]): k, n = int(g.alarm.sum()), len(g); out.append(f"| {cc} | {b} | {k} | {k/n:.4f} | {beta.ppf(1-0.05/4, k+1, n-k):.4f} | {int(g.viol.sum())} |")
open("docs/kdd_expc3_results.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
