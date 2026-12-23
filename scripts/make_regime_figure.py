"""'When to use HPP' figure from the Protocol 14 archive (regime_confirm.csv.gz): HPP - DE-CuSum detection per cell against benign demand relative to the budget."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); matplotlib.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8})
import matplotlib.pyplot as plt
d = pd.read_csv("artifacts/kdd_raw/regime_confirm.csv.gz"); d = d[d.arm.isin(["hpp", "de"])]
p = d.pivot_table(index=["regime", "budget", "demand", "duration", "delay", "rep"], columns="arm", values="detected").dropna(); x = (p.hpp - p.de).groupby(level=["budget", "demand", "duration"]).agg(["mean", "count"]); x.columns = ["diff", "n"]
rng = np.random.default_rng(1); lo, hi = [], []
for k, g in (p.hpp - p.de).groupby(level=["budget", "demand", "duration"]):
    v = g.values; b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]; lo.append(np.percentile(b, 2.5)); hi.append(np.percentile(b, 97.5))
x["lo"], x["hi"] = lo, hi; x = x.reset_index()
fig, ax = plt.subplots(1, 1, figsize=(4.6, 2.6)); col = {0.025: "#7f7f7f", 0.05: "#1f77b4", 0.10: "#2ca02c", 0.20: "#d62728"}; mk = {240: "v", 600: "s", 1200: "o"}
off = {0.025: -0.045, 0.05: -0.015, 0.10: 0.015, 0.20: 0.045}
for _, r in x.iterrows():
    xx = r.demand + off[r.budget]; ax.errorbar(xx, r["diff"], yerr=[[r["diff"] - r.lo], [r.hi - r["diff"]]], fmt=mk[int(r.duration)], color=col[r.budget], ms=4, lw=0.7, capsize=1.5)
ax.axhline(0, color="k", lw=0.6); ax.set_xlabel("benign demand relative to the budget (before onset)"); ax.set_ylabel("HPP $-$ DE-CuSum detection")
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", color=c, label=f"budget {int(b*1000)/10:g}%") for b, c in col.items()] + [Line2D([], [], marker=m, ls="", color="k", label=f"harm {dd} events") for dd, m in mk.items()]
ax.legend(handles=h, fontsize=6, ncol=2, frameon=False, loc="upper left"); fig.tight_layout(); fig.savefig("papers/kdd2027/fig_regime.pdf"); print(x.round(3).to_string())
