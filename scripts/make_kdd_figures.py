"""Figure for the KDD manuscript from the confirmatory run (outputs/kdd_val/confirm.csv)."""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["ps.fonttype"] = 42
import pandas as pd
d = pd.read_csv(sys.argv[1]); out = Path(sys.argv[2])
V2 = "v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr"
arms = [(V2, "V2 (candidate)", "#d95f02", "o"), ("de_cusum@mix", "DE-CuSum-style, mix", "#1b9e77", "s"), ("fixed_reserve@sr", "calendar reserve, SR", "#7570b3", "^"),
        ("paced_gate@sr", "paced gating, SR", "#666666", "v"), ("paced_gate@mix", "paced gating, mix", "#a6761d", "x"), ("full_feedback@mix", "full feedback (uncapped)", "#000000", "D")]
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.35), sharex=True)
bud = [0.05, 0.10, 0.20]
for k, (sc, col, title) in enumerate([("harmful_burst", "detected", "detection, harmful burst"), ("benign_burst", "exhausted", "budget exhausted, benign burst"), ("silent_deterioration", "detected", "detection, silent deterioration")]):
    for a, lab, c, m in arms:
        if col == "exhausted" and a == "full_feedback@mix": continue
        y = [d[(d.arm == a) & (d.scenario == sc) & (d.budget == b)][col].mean() for b in bud]
        ax[k].plot(bud, y, marker=m, color=c, label=lab, lw=1.2, ms=4)
    ax[k].set_title(title, fontsize=8); ax[k].set_xticks(bud); ax[k].set_xticklabels(["5%", "10%", "20%"], fontsize=7); ax[k].tick_params(axis="y", labelsize=7)
    ax[k].set_ylim(-0.02, 1.02); ax[k].grid(alpha=0.25)
ax[0].set_ylabel("probability", fontsize=8); ax[1].set_xlabel("label budget (fraction of events)", fontsize=8)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, fontsize=6.5, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.2, 1, 1)); fig.savefig(out, bbox_inches="tight"); print("ok")
