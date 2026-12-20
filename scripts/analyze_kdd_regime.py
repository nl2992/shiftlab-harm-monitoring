"""Protocol 10 analysis (docs/kdd_regime_protocol.md). Usage: regime.csv [out.md]. Labels with the thresholds frozen in the protocol; writes docs/kdd_regime_results.md and papers/kdd2027/fig_regime.pdf."""
import sys
import numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1]); out = []
def P(s): print(s); out.append(s)
P(f"rows {len(df)}; budget violations {int(df.viol.sum())}; pre-onset alarms {int(df.pre_alarm.sum())}")
keys = ["budget", "demand", "duration", "delay"]
g = df.groupby(keys + ["arm"]).agg(det=("detected", "mean"), exh_pre=("exh_pre", "mean"), rem=("rem_at_onset", "mean")).reset_index()
w = g.pivot_table(index=keys, columns="arm", values=["det", "exh_pre", "rem"]); w.columns = [f"{b}_{a}" if b else a for a, b in w.columns]; w = w.reset_index()
def label(r):
    if max(r.de_det, r.hpp_det, r.hpp_accel_det, r.fixed_reserve_det) < 0.05: return "unresolvable"
    gain = r.hpp_det - r.de_det
    if r.de_exh_pre >= 0.25: return "hpp preserves" if gain >= 0.03 else ("hpp preserves, no detection gain" if r.hpp_rem - r.de_rem >= 0.2 else "depletes, hpp does not help")
    if gain <= -0.03: return "hpp under-acquires, acceleration fixes" if r.hpp_accel_det - r.hpp_det >= 0.03 else "hpp under-acquires, acceleration does not fix"
    return "equal" if abs(gain) < 0.03 else "hpp ahead, no depletion"
w["label"] = w.apply(label, axis=1)
P("\n## Cells per label (160 cells)"); P(w.label.value_counts().to_string())
P("\n## Where each label occurs (share of cells at each factor level)")
for k in keys: P(f"\nby {k}:\n" + pd.crosstab(w[k], w.label).to_string())
P("\n## Mean detection by label (hpp, de, hpp_accel, fixed_reserve)")
P(w.groupby("label")[["hpp_det", "de_det", "hpp_accel_det", "fixed_reserve_det", "de_exh_pre", "hpp_exh_pre", "de_rem", "hpp_rem"]].mean().round(3).to_string())
w.to_csv("docs/kdd_regime_cells.csv", index=False)
open(sys.argv[2] if len(sys.argv) > 2 else "docs/kdd_regime_results.md", "w").write("# Protocol 10 results (regime map)\n\n```\n" + "\n".join(out) + "\n```\n")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
cols = {"hpp preserves": "#1b7837", "hpp preserves, no detection gain": "#a6dba0", "depletes, hpp does not help": "#fdae61", "equal": "#d9d9d9", "hpp ahead, no depletion": "#74add1", "hpp under-acquires, acceleration fixes": "#762a83", "hpp under-acquires, acceleration does not fix": "#b2182b", "unresolvable": "#ffffff"}
fig, axs = plt.subplots(1, 4, figsize=(7.0, 2.0), sharey=True); dem = [0, 0.25, 0.5, 1, 2]; bud = [0.025, 0.05, 0.10, 0.20]
for ax, du in zip(axs, (120, 240, 600, 1200)):
    s = w[(w.duration == du) & (w.delay == 25)]
    for i, b in enumerate(bud):
        for j, d in enumerate(dem):
            r = s[(s.budget == b) & (s.demand == d)]; lab = r.label.iloc[0] if len(r) else "unresolvable"; ax.add_patch(plt.Rectangle((j, i), 1, 1, color=cols[lab], ec="k", lw=0.3))
    ax.set_xlim(0, 5); ax.set_ylim(0, 4); ax.set_xticks(np.arange(5) + .5); ax.set_xticklabels(["0", ".25", ".5", "1", "2"], fontsize=5); ax.set_title(f"harm {du} events", fontsize=6); ax.set_xlabel("benign demand / budget", fontsize=5)
axs[0].set_yticks(np.arange(4) + .5); axs[0].set_yticklabels(["2.5%", "5%", "10%", "20%"], fontsize=5); axs[0].set_ylabel("label budget", fontsize=5)
h = [plt.Rectangle((0, 0), 1, 1, color=c, ec="k", lw=0.3) for c in cols.values()]; fig.legend(h, list(cols), fontsize=4, ncol=4, loc="lower center", frameon=False); fig.tight_layout(rect=(0, 0.14, 1, 1)); fig.savefig("papers/kdd2027/fig_regime.pdf")
