import numpy as np, pandas as pd
rng = np.random.default_rng(20261220)
d = pd.read_csv("outputs/kdd_val/expc2_part1.csv"); e = pd.read_csv("outputs/kdd_val/expc2_part2.csv")
out = ["# Exp C2 / V4 results (protocol kdd_expc2_protocol.md incl. amendment A4; seeds 77,000,000+ and 78,000,000+; 200 reps/cell)", "",
       f"Hard-budget violations (capped arms): part1 {int(d.viol.sum())} / {len(d)} rows, part2 {int(e.viol.sum())} / {len(e)} rows. Calibration (corrected V4): see section at the end.", ""]
def mat(x, arm, sc, corr, col):
    g = x[(x.arm == arm) & (x.scenario == sc) & (x["corr"] == corr)].sort_values(["budget", "rep"]); return g[col].to_numpy().reshape(-1, 200)
def paired(a, b, sc, corr, col="detected", B=2000):
    A, Bm = mat(d, a, sc, corr, col), mat(d, b, sc, corr, col); idx = rng.integers(0, 200, (B, 200))
    diffs = np.array([A[:, i].mean() - Bm[:, i].mean() for i in idx]); return A.mean() - Bm.mean(), *np.percentile(diffs, [2.5, 97.5])
arms = ["v4@sr", "v2@sr", "de_cusum@mix", "fixed_reserve@sr", "paced_gate@sr", "full_feedback@mix"]
for sc, col, ttl in (("harmful_burst", "detected", "Detection, harmful burst (mean of budgets 5/10/20%)"), ("silent_deterioration", "detected", "Detection, silent deterioration"),
                     ("benign_burst", "exhausted", "Budget exhausted, benign burst"), ("benign_burst", "false_alarm", "False alarms, benign burst"), ("stable_null", "false_alarm", "False alarms, stable null")):
    out += [f"## {ttl}", "", "| arm | corr 0 | corr 0.3 | corr 0.5 | corr 0.7 |", "|---|---|---|---|---|"]
    for a in arms: out.append(f"| {a} | " + " | ".join(f"{mat(d, a, sc, c, col).mean():.3f}" for c in (0.0, 0.3, 0.5, 0.7)) + " |")
    out.append("")
out += ["## Detection, harmful burst, by budget (5/10/20%)", "", "| arm | corr 0 | corr 0.5 | corr 0.7 |", "|---|---|---|---|"]
for a in ("v4@sr", "v2@sr", "de_cusum@mix"): out.append(f"| {a} | " + " | ".join(" / ".join(f"{v:.2f}" for v in mat(d, a, 'harmful_burst', c, 'detected').mean(1)) for c in (0.0, 0.5, 0.7)) + " |")
out += ["", "## Pre-registered hypotheses", ""]
for c in (0.5, 0.7):
    dd, lo, hi = paired("v4@sr", "v2@sr", "harmful_burst", c); out.append(f"- H-V4a corr {c}: V4 - V2 pooled harmful-burst detection {dd:+.3f} (95% CI [{lo:+.3f}, {hi:+.3f}]); need >= +0.10 with lower bound > 0 -> {'MET' if dd >= 0.10 and lo > 0 else 'NOT MET'}")
dd, lo, hi = paired("v4@sr", "v2@sr", "harmful_burst", 0.0); ex, elo, ehi = paired("v4@sr", "v2@sr", "benign_burst", 0.0, "exhausted")
out.append(f"- H-V4b corr 0: detection V4 - V2 {dd:+.3f} [{lo:+.3f}, {hi:+.3f}], need lower bound > -0.05 -> {'MET' if lo > -0.05 else 'NOT MET'}; benign exhaustion V4 - V2 {ex:+.3f} [{elo:+.3f}, {ehi:+.3f}], need <= +0.05 (point) -> {'MET' if ex <= 0.05 else 'NOT MET'}")
out += ["- H-V4c (reported, no gate): V4 - de_cusum@mix pooled harmful-burst detection: " + "; ".join(f"corr {c}: {paired('v4@sr','de_cusum@mix','harmful_burst',c)[0]:+.3f} [{paired('v4@sr','de_cusum@mix','harmful_burst',c)[1]:+.3f}, {paired('v4@sr','de_cusum@mix','harmful_burst',c)[2]:+.3f}]" for c in (0.0, 0.3, 0.5, 0.7)), ""]
out += ["## Part 2: further stress (descriptive; budgets 10% / 20%; V4 shown with an uninformative proxy)", "", "| scenario / condition | arm | detection | benign-budget exhausted | false alarm |", "|---|---|---|---|---|"]
for (sc, cond), g in e.groupby(["scenario", "cond"], sort=False):
    for a in ("v2@sr", "v4@sr", "de_cusum@mix", "fixed_reserve@sr", "paced_gate@sr", "full_feedback@mix"):
        x = g[g.arm == a]; out.append(f"| {sc} / {cond} | {a} | " + " / ".join(f"{x[x.budget == b].detected.mean():.2f}" for b in (0.1, 0.2)) + " | " + " / ".join(f"{x[x.budget == b].exhausted.mean():.2f}" for b in (0.1, 0.2)) + " | " + f"{x.false_alarm.mean():.3f} |")
c = pd.read_csv("outputs/kdd_val/expc2_calib.csv"); from scipy.stats import beta
out += ["", "## Calibration of corrected V4 (boundary burst, excess exactly eps, 3000 paths each; simultaneous CP upper bound over 4 cells)", "", "| proxy corr | budget | alarms | rate | CP upper | violations |", "|---|---|---|---|---|---|"]
for (cc, b), g in c.groupby(["corr", "budget"]):
    k, n = int(g.alarm.sum()), len(g); out.append(f"| {cc} | {b} | {k} | {k/n:.4f} | {beta.ppf(1-0.05/4, k+1, n-k):.4f} | {int(g.viol.sum())} |")
open("docs/kdd_expc2_results.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
