import sys
import numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); V2 = "v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr"; CMP = "de_cusum@mix"
rng = np.random.default_rng(20261219); out = ["# Confirmatory results (seeds 73000000+, 300 paired reps per cell; protocol kdd_confirmatory_protocol.md)", ""]
reps = d.rep.max() + 1
def mat(arm, sc, col):
    x = d[(d.arm == arm) & (d.scenario == sc)].sort_values(["family", "budget", "rep"])
    return x[col].to_numpy().reshape(-1, reps)
def paired(a, b, sc, col, B=2000):
    A, Bm = mat(a, sc, col), mat(b, sc, col); idx = rng.integers(0, reps, (B, reps))
    diffs = np.array([A[:, i].mean() - Bm[:, i].mean() for i in idx]); return A.mean() - Bm.mean(), *np.percentile(diffs, [2.5, 97.5])
arms = list(d.arm.unique())
out += ["## Descriptive regime map: detection (harmful_burst, strong) by family/budget", "", "| arm | " + " | ".join(f"{f} r={r}" for f in "AB" for r in (0.05, .1, .2)) + " | mean |", "|---|" + "---|" * 7]
for a in arms:
    m = mat(a, "harmful_burst", "detected").mean(1); out.append(f"| {a} | " + " | ".join(f"{v:.2f}" for v in m) + f" | {m.mean():.3f} |")
for sc, col, title in (("benign_burst", "exhausted", "budget exhaustion on benign bursts"), ("benign_burst", "false_alarm", "false alarms, benign burst"), ("stable_null", "false_alarm", "false alarms, stable null"),
                       ("silent_deterioration", "detected", "detection, silent deterioration"), ("transient_harmful_burst", "detected", "detection, transient harmful burst")):
    out += ["", f"## {title}", "", "| arm | " + " | ".join(f"{f} r={r}" for f in "AB" for r in (0.05, .1, .2)) + " | mean |", "|---|" + "---|" * 7]
    for a in arms:
        m = mat(a, sc, col).mean(1); out.append(f"| {a} | " + " | ".join(f"{v:.2f}" for v in m) + f" | {m.mean():.3f} |")
out += ["", "## Gate evaluation (candidate V2 vs de_cusum@mix)", ""]
dd, lo, hi = paired(V2, CMP, "harmful_burst", "detected")
v2h = d[(d.arm == V2) & (d.scenario == "harmful_burst")]; cmph = d[(d.arm == CMP) & (d.scenario == "harmful_burst")]
c1a = lo > 0.0 and dd >= 0.10
delay_ratio = cmph.delay.mean() / v2h.delay.mean()
cov = v2h.coverage.mean()
viol = d[(d.arm != "full_feedback@mix") & (d.spent_frac > 1 + 1e-9)].shape[0]
out += [f"- C1(a) detection difference V2 - comparator, harmful_burst pooled: {dd:+.3f} (95% paired CI [{lo:+.3f}, {hi:+.3f}]); need >= +0.10 with lower bound > 0 -> {'MET' if c1a else 'NOT MET'}",
        f"- C1(a') censored-delay ratio comparator/V2 = {delay_ratio:.2f} (need >= 1.5 at comparable detection) -> {'MET' if delay_ratio >= 1.5 and abs(dd) < 0.03 else 'NOT MET'}",
        f"- C1(b) V2 mean coverage in harmful_burst cells = {cov:.3f} (need >= 0.90) -> {'MET' if cov >= 0.9 else 'NOT MET'}",
        f"- C1(c) hard-budget violations (spent > budget, capped arms): {viol} -> {'MET' if viol == 0 else 'NOT MET'}"]
c1 = (c1a or (delay_ratio >= 1.5 and abs(dd) < 0.03)) and cov >= 0.9 and viol == 0
out.append(f"- **C1 overall: {'PASS' if c1 else 'FAIL'}**")
c2 = True
for sc in ("silent_deterioration", "transient_harmful_burst"):
    dd2, lo2, hi2 = paired(V2, CMP, sc, "detected"); ok = lo2 > -0.03; c2 &= ok
    out.append(f"- C2 {sc}: V2 - comparator {dd2:+.3f} [{lo2:+.3f}, {hi2:+.3f}]; need lower bound > -0.03 -> {'MET' if ok else 'NOT MET'}")
out.append(f"- **C2 overall: {'PASS' if c2 else 'FAIL'}**")
best = max(arms, key=lambda a: mat(a, "harmful_burst", "detected").mean()); out.append(f"- Highest pooled harmful-burst detection among all arms: {best} ({mat(best, 'harmful_burst', 'detected').mean():.3f}); full feedback reference {mat('full_feedback@mix', 'harmful_burst', 'detected').mean():.3f}")
open("docs/kdd_confirmatory_results.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
