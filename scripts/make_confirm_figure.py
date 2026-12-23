"""Figure: held-out-stake growth ratio against the q/r prediction, and detection gain, from docs/fair_comparison_alt_summary.csv (strong harm)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["ps.fonttype"] = 42
import pandas as pd

d = pd.read_csv("docs/fair_comparison_alt_summary.csv")
d = d[d.harm == "strong"]
order = ["sparse", "low", "medium", "high"]
rho = {"sparse": 0.05, "low": 0.09, "medium": 0.25, "high": 0.40}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8))
for k, reg in enumerate(order):
    g = d[d.regime == reg].sort_values("budget")
    c = f"C{k}"
    ok = g.growth_lo975.notna()
    ax[0].plot(g.predicted, g.growth_ratio.where(ok), "o", color=c, label=f"{reg} ({rho[reg]:.0%})")
    ax[1].plot(g.budget, g["diff"], "-o", color=c, label=reg)
lim = [1.5, 25]
ax[0].plot(lim, lim, "k--", lw=0.8); ax[0].set(xscale="log", yscale="log", xlabel="predicted $q/r$", ylabel="measured held-out-stake ratio", title="growth ratio")
ax[0].set_xticks([2,5,10,20]); ax[0].set_xticklabels(["2","5","10","20"]); ax[0].set_yticks([2,5,10,20]); ax[0].set_yticklabels(["2","5","10","20"]); ax[0].minorticks_off()
ax[0].legend(fontsize=7, title="regime (disagreement)", title_fontsize=7)
ax[1].set(xscale="log", xlabel="label budget $r$", ylabel="detection gain (gated - uniform)", title="detection gain, strong harm")
ax[1].set_xticks([0.02,0.05,0.1,0.2]); ax[1].set_xticklabels(["0.02","0.05","0.1","0.2"]); ax[1].minorticks_off()
ax[1].axhline(0, color="k", lw=0.6)
fig.text(0.01, 0.01, "Points without a usable interval (uniform growth near 0) omitted from the left panel.", fontsize=6)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("papers/kdd2027/fig_confirm.pdf")
print(d.groupby("regime").size().to_dict())
