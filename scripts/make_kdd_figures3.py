"""T22 figures from archived raw data: frontier, later-episode detection by delay, real-stream panel. Output: papers/kdd2027/fig_{frontier,hpp,real}.pdf"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "artifacts/kdd_raw/"; O = "papers/kdd2027/"; plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
# 1 frontier (held-out)
d = pd.read_csv(R + "baselines_eval.csv.gz"); pts = []
for (f, c), g in d.groupby(["family", "cfg"]): pts.append((f, c, g[g.scenario.isin(LATE)].detected.mean(), g[g.scenario == "benign_burst"].exhausted.mean()))
p = pd.DataFrame(pts, columns=["family", "cfg", "late", "exh"]); lab = {"de_linpace": "DE + horizon pacing (HPP)", "v2": "V2", "v2_noburst": "V2, no trigger", "de": "DE-CuSum (tuned)", "de_pendcap": "DE + pending cap", "de_reserve": "DE + reserve", "paced_gate": "paced gating", "fixed_reserve": "calendar reserve"}
col = {"de_linpace": "#1b7837", "v2": "#2166ac", "v2_noburst": "#74add1", "de": "#b2182b", "de_pendcap": "#ef8a62", "de_reserve": "#999999", "paced_gate": "#762a83", "fixed_reserve": "#444444"}
fig, ax = plt.subplots(figsize=(3.4, 2.6))
for f, g in p.groupby("family"): ax.scatter(g.exh, g.late, s=34 if f == "de_linpace" else 22, color=col[f], label=lab[f], zorder=3, marker="o" if f in ("de_linpace", "v2", "de") else "s")
ax.set_xlabel("benign-burst budget exhaustion (lower is better)"); ax.set_ylabel("later-episode detection"); ax.legend(fontsize=5.5, frameon=False, loc="lower right"); fig.tight_layout(); fig.savefig(O + "fig_frontier.pdf"); plt.close(fig)
# 2 HPP vs DE by delay (fresh seeds)
h = pd.read_csv(R + "hpp.csv.gz"); key = ["family", "scenario", "onset", "delay", "budget", "rep"]; fig, axs = plt.subplots(1, 2, figsize=(3.4, 2.2), sharey=False)
for ax, (nm, sc, col_) in zip(axs, (("later-episode detection", LATE, "detected"), ("benign-burst exhaustion", ["benign_burst"], "exhausted"))):
    for fam, ls in (("A", "-"), ("C", "--")):
        for arm, c in (("hpp", "#1b7837"), ("de", "#b2182b")):
            s = h[(h.family == fam) & h.scenario.isin(sc) & h.arm.eq(arm) & h.budget.eq(0.10)]; m = s.groupby("delay")[col_].mean(); ax.plot(m.index, m.values, ls, color=c, marker="o", ms=3, label=f"{'HPP' if arm == 'hpp' else 'DE-CuSum'} ({fam})")
    ax.set_title(nm, fontsize=7); ax.set_xlabel("label delay (events)")
axs[0].legend(fontsize=5, frameon=False); fig.tight_layout(); fig.savefig(O + "fig_hpp.pdf"); plt.close(fig)
# 3 real streams: budget kept at prefix end and per-task detection difference
r = pd.read_csv(R + "realprefix2.csv.gz"); rd = pd.read_csv(R + "realdelay.csv.gz"); ff = rd[(rd.arm == "full_feedback@sr") & (rd.delay == 0) & (rd["null"] == 0)]; inf = set(zip(ff[ff.alarm >= 0].ds, ff[ff.alarm >= 0].task.astype(str)))
r["task"] = r.task.astype(str); r = r[(r["null"] == 0) & r.delay.isin([25, 100])]; r = r[[(a, b) in inf for a, b in zip(r.ds, r.task)]]
w = r.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values="nat_alarm"); dd = (w["hpp@sr"] - w["de_cusum@sr"]).groupby(level=["ds", "task"]).mean().sort_values()
rem = r.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values="rem_at_prefix_end").groupby(level=["ds", "task"]).mean()
fig, axs = plt.subplots(1, 2, figsize=(3.4, 2.4), gridspec_kw={"width_ratios": [1, 1.4]})
axs[0].bar(["DE-CuSum", "HPP"], [rem["de_cusum@sr"].mean(), rem["hpp@sr"].mean()], color=["#b2182b", "#1b7837"]); axs[0].set_ylim(0, 1); axs[0].set_title("budget left at prefix end", fontsize=7)
cc = {"gas": "#2166ac", "eia": "#1b7837", "c5b": "#b2182b"}; axs[1].barh(range(len(dd)), dd.values, color=[cc[i[0]] for i in dd.index]); axs[1].set_yticks([]); axs[1].axvline(0, color="k", lw=.5); axs[1].set_title("detection difference per task", fontsize=7)
for k, v in cc.items(): axs[1].barh([], [], color=v, label={"gas": "gas", "eia": "EIA", "c5b": "OpenML"}[k])
axs[1].legend(fontsize=5.5, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.25)); fig.tight_layout(); fig.savefig(O + "fig_real.pdf"); plt.close(fig)
print("ok", len(dd))
