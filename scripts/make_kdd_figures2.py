"""Figures for the delayed-feedback manuscript: fig_ceiling.pdf (T5/T7) and fig_delay.pdf (Phase 2 confirmatory)."""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["ps.fonttype"] = 42
sys.path.insert(0, "scripts")
from kdd_information_bounds import kappa, max_power
RHO, E1 = 0.41, 0.30
k = kappa(RHO, E1); ds = np.arange(0, 601, 10)
fig, ax = plt.subplots(figsize=(3.3, 2.3))
for D, c in ((150, "#b2182b"), (300, "#ef8a62"), (600, "#4575b4")):
    ax.plot(ds, [max_power(k * RHO * max(D - d, 0)) for d in ds], label=f"deadline D={D}", color=c)
ax.set_xlabel("label delay d (events)"); ax.set_ylabel("power ceiling"); ax.set_ylim(0, 1.03); ax.legend(frameon=False, fontsize=7); ax.tick_params(labelsize=7)
fig.tight_layout(); fig.savefig("papers/kdd2027/fig_ceiling.pdf")
d = pd.read_csv("outputs/ablate_confirm.csv")
H = d[(d.scenario == "harmful_burst") & (d.harm == "strong")]; B = d[d.scenario == "benign_burst"]
arms = [("de", "DE-CuSum (SR)", "#d95f02"), ("v2", "V2 (SR)", "#1b9e77"), ("fixed_reserve", "calendar reserve", "#7570b3"), ("de_pa", "DE-CuSum, defer-pause", "#e7298a"), ("full_feedback", "full feedback", "#666666")]
fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.3))
for ax, (title, df, col, bud) in zip(axs, (("detection, harmful burst (10%)", H, "detected", 0.10), ("detection, harmful burst (20%)", H, "detected", 0.20), ("budget exhausted, benign burst (10%)", B, "exhausted", 0.10))):
    for a, lab, c in arms:
        g = df[(df.arm == a) & (df.budget == bud)].groupby("delay")[col]; m = g.mean(); se = g.std() / np.sqrt(g.size())
        ax.errorbar(m.index, m.values, yerr=1.96 * se.values, marker="o", ms=3, lw=1, color=c, label=lab, capsize=1.5)
    ax.set_title(title, fontsize=8); ax.set_xlabel("label delay (events)", fontsize=8); ax.tick_params(labelsize=7); ax.set_ylim(0, 1.02)
axs[0].set_ylabel("probability", fontsize=8); axs[0].legend(frameon=False, fontsize=6, loc="upper left")
fig.tight_layout(); fig.savefig("papers/kdd2027/fig_delay.pdf"); print("ok")
