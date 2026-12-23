"""Figure 1 data and plot: remaining budget over time through a benign burst then a harmful burst (seeds 99,400,000; 200 reps; delay 25; budget 10%)."""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg"); matplotlib.rcParams["pdf.fonttype"] = 42; matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt
sys.path.insert(0, "scripts")
import run_kdd_ablate as ab
from run_kdd_validation import build
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import run_monitor
REPS, N = 200, 2400; ARMS = [("de", "DE-CuSum-style", "#d95f02"), ("hpp", "HPP", "#1b9e77"), ("fixed_reserve", "calendar reserve", "#7570b3")]; curves = {a: [] for a, _, _ in ARMS}
for rep in range(REPS):
    st = make_stream(StreamSpec("benign_then_harm", family="A", harm="strong", onset_frac=0.5), 99_400_000 + rep)
    for a, _, _ in ARMS:
        kind, ps = {"de": ab.ARMS["de"], "hpp": ("delin", dict(h=0.03, b=0.002, on_boost=1.0)), "fixed_reserve": ab.ARMS["fixed_reserve"]}[a]; r = run_monitor(st, build((kind, ps)), 0.10, engine="sr", delay=25, drain=True, record=True)
        q = np.zeros(N, bool); q[: len(r.queried)] = r.queried; spent = np.cumsum(np.where(q, st.price, 0.0)); curves[a].append(1 - spent / r.budget)
fig, ax = plt.subplots(figsize=(3.4, 2.4))
for a, lab, c in ARMS:
    M = np.array(curves[a]); ax.plot(np.arange(N), M.mean(0), color=c, label=lab, lw=1.3); ax.fill_between(np.arange(N), np.quantile(M, .1, 0), np.quantile(M, .9, 0), color=c, alpha=.18, lw=0)
ax.axvspan(0.2 * N, 0.5 * N, color="#999999", alpha=.15, lw=0); ax.axvline(0.5 * N, color="k", lw=.8, ls=":")
ax.text(0.2 * N + 20, 0.04, "benign burst", fontsize=6.5); ax.text(0.5 * N + 20, 0.34, "harmful onset", fontsize=6.5)
ax.set_xlabel("event", fontsize=8); ax.set_ylabel("remaining budget (fraction)", fontsize=8); ax.set_ylim(0, 1.02); ax.tick_params(labelsize=7); ax.legend(frameon=False, fontsize=7, loc="upper right", bbox_to_anchor=(1.0, 1.0), borderaxespad=0.1)
fig.tight_layout(); fig.savefig("papers/kdd2027/fig_depletion.pdf")
on = int(0.5 * N); print({a: (round(float(np.mean([c[on] for c in curves[a]])), 3), round(float(np.quantile([c[on] for c in curves[a]], .1)), 3)) for a, _, _ in ARMS}, "mean/10pct remaining at onset")
