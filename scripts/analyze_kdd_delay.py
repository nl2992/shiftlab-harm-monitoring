import numpy as np, pandas as pd
rng = np.random.default_rng(20261222); d = pd.read_csv("outputs/kdd_val/delay_confirm.csv"); R = 300
out = ["# Delay lead: confirmatory results (protocol kdd_delay_protocol.md; seeds 80,000,000+; 300 reps/cell)", "", f"Hard-budget violations (capped arms): {int(d.viol.sum())} in {len(d)} rows.", ""]
def sel(fam, sc, delays, budgets, arm, col="detected"):
    x = d[(d.family == fam) & (d.scenario == sc) & d.delay.isin(delays) & d.budget.isin(budgets) & (d.arm == arm)].sort_values(["delay", "budget", "rep"]); return x[col].to_numpy().reshape(-1, R)
def paired(fam, sc, delays, budgets, a, b, col="detected", ref=None):
    A, B = sel(fam, sc, delays, budgets, a, col), sel(fam, sc, delays, budgets, b, col); idx = rng.integers(0, R, (2000, R))
    df = np.array([A[:, i].mean() - B[:, i].mean() for i in idx]); return A.mean() - B.mean(), *np.percentile(df, [2.5, 97.5])
for fam in "AB":
    for sc in ("harmful_burst", "transient_harmful_burst", "benign_burst"):
        col = "exhausted" if sc == "benign_burst" else "detected"
        out += [f"## Family {fam}, {sc}: {'budget exhausted' if col == 'exhausted' else 'detection'} by delay (5/10/20% budgets)", "", "| arm | delay 0 | 5 | 25 | 100 |", "|---|---|---|---|---|"]
        for a in ("v2@sr", "de_cusum@mix", "de_cusum@sr", "fixed_reserve@sr", "paced_gate@sr", "full_feedback@mix"):
            out.append(f"| {a} | " + " | ".join(" / ".join(f"{v:.2f}" for v in sel(fam, sc, (dl,), (0.05, 0.1, 0.2), a, col).mean(1)) for dl in (0, 5, 25, 100)) + " |")
        out.append("")
out += ["## Gates", ""]
g1 = paired("A", "harmful_burst", (25, 100), (0.10,), "v2@sr", "de_cusum@mix"); ok1 = g1[0] >= 0.10 and g1[1] > 0
g2 = paired("A", "harmful_burst", (25, 100), (0.10,), "v2@sr", "de_cusum@sr"); ok2 = g2[1] > 0
g3 = paired("A", "harmful_burst", (5, 25, 100), (0.05, 0.10, 0.20), "v2@sr", "de_cusum@mix"); ok3 = g3[1] > 0
a100 = sel("A", "harmful_burst", (100,), (0.10,), "de_cusum@mix"); a0 = sel("A", "harmful_burst", (0,), (0.10,), "de_cusum@mix"); idx = rng.integers(0, R, (2000, R))
df = np.array([a100[:, i].mean() - a0[:, i].mean() for i in idx]); g4 = (a100.mean() - a0.mean(), *np.percentile(df, [2.5, 97.5])); ok4 = g4[0] <= -0.15 and g4[2] < 0
g5 = paired("A", "benign_burst", (25, 100), (0.05, 0.10, 0.20), "v2@sr", "de_cusum@mix", "exhausted"); ok5 = g5[0] <= 0.10 and d.viol.sum() == 0
f = lambda g: f"{g[0]:+.3f} [{g[1]:+.3f}, {g[2]:+.3f}]"
out += [f"- G1 (A, harmful, 10%, delays 25+100): V2@sr - de_cusum@mix {f(g1)}; need >= +0.10 and lower > 0 -> {'MET' if ok1 else 'NOT MET'}",
        f"- G2 (same cells): V2@sr - de_cusum@sr {f(g2)}; need lower > 0 -> {'MET' if ok2 else 'NOT MET'}",
        f"- G3 (A, harmful, all delays>0 x all budgets): V2@sr - de_cusum@mix {f(g3)}; need lower > 0 -> {'MET' if ok3 else 'NOT MET'}",
        f"- G4 (de_cusum@mix, A, harmful, 10%): delay 100 minus delay 0 {f(g4)}; need <= -0.15 and upper < 0 -> {'MET' if ok4 else 'NOT MET'}",
        f"- G5 (A, benign burst, delays 25+100, all budgets): exhaustion V2 - de_cusum@mix {f(g5)}; need <= +0.10 and 0 budget violations -> {'MET' if ok5 else 'NOT MET'}", "",
        f"**Lead {'CONFIRMED' if (ok1 and ok2 and ok4) else 'NOT CONFIRMED'}** (rule: G1, G2 and G4 must hold; G3, G5 qualify scope).", ""]
open("docs/kdd_delay_results.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
