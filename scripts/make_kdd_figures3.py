"""T22 figures from archived raw data: frontier, later-episode detection by delay, real-stream panel. Output: papers/kdd2027/fig_{frontier,hpp,real}.pdf"""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["ps.fonttype"] = 42
R = "artifacts/kdd_raw/"; O = "papers/kdd2027/"; plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
# 1 frontier (held-out, Protocol 11 seeds 96.5M, plus the PID pacer of amendment 4 on seeds 99.6M)
pts = []
for fn in ("baselines2_eval.csv.gz", "baselines3_eval.csv.gz"):
    d = pd.read_csv(R + fn)
    for (f, c), g in d.groupby(["family", "cfg"]):
        if fn.startswith("baselines3") and f in ("de", "de_linpace"): continue
        pts.append((f, c, g[g.scenario.isin(LATE)].detected.mean(), g[g.scenario == "benign_burst"].exhausted.mean()))
p = pd.DataFrame(pts, columns=["family", "cfg", "late", "exh"])
lab = {"de_linpace": "HPP", "forecast_pace": "forecast-aware pacing", "pace_nopause": "pacing, no pause", "de": "DE-CuSum (tuned)", "de_reserve": "DE + reserve", "paced_gate": "paced gating", "fixed_reserve": "calendar reserve", "risk_active": "active-risk proxy", "pid_pace": "PID pacing", "pid_pause": "PID + pause"}
col = {"de_linpace": "#1b7837", "forecast_pace": "#5aae61", "pace_nopause": "#a6dba0", "de": "#b2182b", "de_reserve": "#999999", "paced_gate": "#762a83", "fixed_reserve": "#444444", "risk_active": "#bbbbbb", "pid_pace": "#e08214", "pid_pause": "#2166ac"}
fig, ax = plt.subplots(figsize=(3.4, 2.6))
for f, g in p.groupby("family"): ax.scatter(g.exh, g.late, s=34 if f == "de_linpace" else 22, color=col[f], label=lab[f], zorder=3, marker="o" if f in ("de_linpace", "de", "forecast_pace", "pace_nopause") else "s")
ax.set_xlabel("benign-burst budget exhaustion (lower is better)"); ax.set_ylabel("later-episode detection"); ax.legend(fontsize=4.8, frameon=False, loc="center right"); fig.tight_layout(); fig.savefig(O + "fig_frontier.pdf"); plt.close(fig)
# 2 HPP vs DE by delay (fresh seeds)
h = pd.read_csv(R + "hpp.csv.gz"); key = ["family", "scenario", "onset", "delay", "budget", "rep"]; fig, axs = plt.subplots(1, 2, figsize=(3.4, 2.2), sharey=False)
for ax, (nm, sc, col_) in zip(axs, (("later-episode detection", LATE, "detected"), ("benign-burst exhaustion", ["benign_burst"], "exhausted"))):
    for fam, ls in (("A", "-"), ("C", "--")):
        for arm, c in (("hpp", "#1b7837"), ("de", "#b2182b")):
            s = h[(h.family == fam) & h.scenario.isin(sc) & h.arm.eq(arm) & h.budget.eq(0.10)]; m = s.groupby("delay")[col_].mean(); ax.plot(m.index, m.values, ls, color=c, marker="o", ms=3, label=f"{'HPP' if arm == 'hpp' else 'DE-CuSum'} ({fam})")
    ax.set_title(nm, fontsize=7); ax.set_xlabel("label delay (events)")
axs[0].legend(fontsize=5, frameon=False); fig.tight_layout(); fig.savefig(O + "fig_hpp.pdf"); plt.close(fig)
# 3 real streams (Protocol 15 panel, 17 informative tasks): budget kept at prefix end and per-task detection difference
pre = pd.read_csv(R + "p15_prefix.csv.gz"); chr_ = pd.read_csv(R + "p15_chron.csv.gz")
for d_ in (pre, chr_): d_["task"] = d_.task.astype(str)
ff = chr_[(chr_.arm == "full_feedback@sr") & (chr_.delay == 0) & (chr_.alarm >= 0)]; inf = set(zip(ff.ds, ff.task)); fam = pre.drop_duplicates(["ds", "task"]).set_index(["ds", "task"]).family.to_dict()
r = pre[(pre["null"] == 0) & pre.delay.isin([25, 100])]; r = r[[(a, b) in inf for a, b in zip(r.ds, r.task)]]
w = r.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values="nat_alarm"); dd = (w["hpp@sr"] - w["de_cusum@sr"]).groupby(level=["ds", "task"]).mean()
dd = dd.iloc[np.argsort([fam[k] + "%09.3f" % v for k, v in zip(dd.index, dd.values)])] if False else dd.sort_values()
rem = r.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values="rem_at_prefix_end").groupby(level=["ds", "task"]).mean()
fig, axs = plt.subplots(1, 2, figsize=(3.4, 2.4), gridspec_kw={"width_ratios": [1, 1.4]})
axs[0].bar(["DE-CuSum", "HPP"], [rem["de_cusum@sr"].mean(), rem["hpp@sr"].mean()], color=["#b2182b", "#1b7837"]); axs[0].set_ylim(0, 1); axs[0].set_title("budget left at prefix end", fontsize=7)
names = {"F1 sensor": "sensor", "F3 energy": "energy", "F4 transport/ecology": "transport", "F5 finance": "finance"}; cc = {"F1 sensor": "#2166ac", "F3 energy": "#1b7837", "F4 transport/ecology": "#e08214", "F5 finance": "#b2182b"}
fm = dd.groupby([fam[k] for k in dd.index]).agg(["mean", "size"]); order = list(cc.keys()); fm = fm.loc[order]; ys = np.arange(len(fm))
axs[1].barh(ys, fm["mean"].values, color=[cc[k] for k in fm.index]); axs[1].set_yticks(ys); axs[1].set_yticklabels([f"{names[k]} ({int(n)})" for k, n in zip(fm.index, fm["size"])], fontsize=6); axs[1].invert_yaxis()
axs[1].axvline(0, color="k", lw=.5); axs[1].axvline(fm["mean"].mean(), color="k", lw=.8, ls=":"); axs[1].set_title("detection difference by family", fontsize=7); axs[1].tick_params(labelsize=6)
fig.tight_layout(); fig.savefig(O + "fig_real.pdf"); plt.close(fig)
print("ok", len(dd), sorted(set(fam.values())))
