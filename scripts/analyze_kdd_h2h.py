"""Head-to-head on validation seeds: frozen score + paired bootstrap (resample reps within cell). Usage: analyze_kdd_h2h.py h2h.csv CANDIDATE OUT.md"""
import sys
import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1]); cand = sys.argv[2]; out = sys.argv[3]
arms = list(d.arm.unique()); cells = d[["family", "scenario", "budget"]].drop_duplicates().values.tolist()
reps = d.rep.max() + 1
M = {}  # (arm, scenario) -> array [cell, rep] of the relevant indicator
for sc, col in (("harmful_burst", "detected"), ("benign_burst", "exhausted"), ("benign_burst", "false_alarm"), ("stable_null", "false_alarm")):
    for a in arms:
        x = d[(d.arm == a) & (d.scenario == sc)].sort_values(["family", "budget", "rep"])
        M[(a, sc, col)] = x[col].to_numpy().reshape(-1, reps)

def score(a, idx):
    det = M[(a, "harmful_burst", "detected")][:, idx].mean()
    exh = M[(a, "benign_burst", "exhausted")][:, idx].mean()
    fa = np.concatenate([M[(a, "benign_burst", "false_alarm")][:, idx], M[(a, "stable_null", "false_alarm")][:, idx]]).mean()
    return det - 0.5 * exh - max(0, fa - 0.05), det, exh, fa

rng = np.random.default_rng(20261219)
full = np.arange(reps)
lines = ["# Head-to-head on validation seeds", "", f"Candidate: `{cand}`. Frozen score = detection(harmful) - 0.5 exhaustion(benign) - max(0, FA - 0.05); 200 paired reps/cell; paired bootstrap (2000) over reps.", "",
         "| arm | score | detection | benign exhaustion | FA | candidate minus arm (95% CI) |", "|---|---|---|---|---|---|"]
boots = rng.integers(0, reps, size=(2000, reps))
for a in arms:
    s, de, ex, fa = score(a, full)
    if a == cand:
        lines.append(f"| **{a}** | {s:.3f} | {de:.3f} | {ex:.3f} | {fa:.3f} | - |"); continue
    diffs = [score(cand, b)[0] - score(a, b)[0] for b in boots]
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    lines.append(f"| {a} | {s:.3f} | {de:.3f} | {ex:.3f} | {fa:.3f} | {score(cand, full)[0]-s:+.3f} [{lo:+.3f}, {hi:+.3f}] |")
# per-budget detection
lines += ["", "## Detection (harmful burst) by family and budget", "", "| arm | " + " | ".join(f"{f} r={r}" for f in "AB" for r in (0.05, 0.10, 0.20)) + " |", "|---|" + "---|" * 6]
for a in arms:
    x = M[(a, "harmful_burst", "detected")].mean(axis=1)
    lines.append(f"| {a} | " + " | ".join(f"{v:.2f}" for v in x) + " |")
lines += ["", "## Budget exhaustion on benign burst by family and budget", "", "| arm | " + " | ".join(f"{f} r={r}" for f in "AB" for r in (0.05, 0.10, 0.20)) + " |", "|---|" + "---|" * 6]
for a in arms:
    x = M[(a, "benign_burst", "exhausted")].mean(axis=1)
    lines.append(f"| {a} | " + " | ".join(f"{v:.2f}" for v in x) + " |")
open(out, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
