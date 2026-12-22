"""Protocol 14 analysis (docs/kdd_regime_confirm_protocol.md). Usage: regime_confirm.csv out.txt. Labels as Protocol 10; paired bootstrap 10,000 resamples, seed 1."""
import sys, numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1]); old = pd.read_csv("docs/kdd_regime_cells.csv"); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
P(f"rows {len(df)}; budget violations {int(df.viol.sum())}; pre-onset alarms {int(df.pre_alarm.sum())}")
keys = ["regime", "budget", "demand", "duration", "delay"]
def boot(x, B=10000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
f3 = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f},{t[2]:+.3f}]"
def label(m):
    gain = m["hpp_det"] - m["de_det"]
    if max(m["de_det"], m["hpp_det"], m["hpp_accel_det"], m["fixed_reserve_det"]) < 0.05: return "unresolvable"
    if m["de_exh"] >= 0.25: return "hpp preserves" if gain >= 0.03 else ("hpp preserves, no detection gain" if m["hpp_rem"] - m["de_rem"] >= 0.2 else "depletes, hpp does not help")
    if gain <= -0.03: return "hpp under-acquires, acceleration fixes" if m["hpp_accel_det"] - m["hpp_det"] >= 0.03 else "hpp under-acquires, acceleration does not fix"
    return "equal" if abs(gain) < 0.03 else "hpp ahead, no depletion"
rows = []
for k, g in df.groupby(keys, sort=False):
    pv = lambda col: g.pivot_table(index="rep", columns="arm", values=col)
    d, e, r = pv("detected"), pv("exh_pre"), pv("rem_at_onset")
    m = dict(zip(keys, k)); m.update({f"{a}_det": d[a].mean() for a in d.columns}); m["de_exh"] = e["de"].mean(); m["hpp_exh"] = e["hpp"].mean(); m["de_rem"] = r["de"].mean(); m["hpp_rem"] = r["hpp"].mean()
    m["label"] = label(m); ci = boot(d["hpp"] - d["de"]); ca = boot(d["hpp_accel"] - d["hpp"]); cr = boot(r["hpp"] - r["de"])
    m["gain"], m["gain_lo"], m["gain_hi"] = ci; m["acc"], m["acc_lo"], m["acc_hi"] = ca; m["rem_gain"] = cr[0]
    o = old[(old.budget == k[1]) & (old.demand == k[2]) & (old.duration == k[3]) & (old.delay == k[4])].iloc[0]; m["old_label"] = o.label
    same = m["label"] == o.label
    if m["label"] in ("hpp ahead, no depletion", "hpp preserves"): m["confirmed"] = same and ci[1] > 0
    elif m["label"].startswith("hpp under-acquires"): m["confirmed"] = same and ci[2] < 0
    elif m["label"] == "equal": m["confirmed"] = same and ci[1] > -0.05 and ci[2] < 0.05
    else: m["confirmed"] = same
    rows.append(m)
W = pd.DataFrame(rows); W.to_csv("docs/kdd_regime_confirm_cells.csv", index=False)
pd.set_option("display.width", 250)
P("\n## Per cell (hpp - de detection with paired CI; Protocol 10 label vs new label)")
for r in W.itertuples(): P(f"{r.regime} b={r.budget:<5} dem={r.demand:<4} harm={r.duration:<5} d={r.delay:<3} | de {r.de_det:.3f} hpp {r.hpp_det:.3f} acc {r.hpp_accel_det:.3f} res {r.fixed_reserve_det:.3f} | hpp-de {r.gain:+.3f} [{r.gain_lo:+.3f},{r.gain_hi:+.3f}] | de exh {r.de_exh:.2f} rem {r.de_rem:.2f}/{r.hpp_rem:.2f} | old: {r.old_label} | new: {r.label} | {'CONFIRMED' if r.confirmed else 'not confirmed'}")
P("\n## Regime summary")
for g, s in W.groupby("regime"):
    n, c = len(s), int(s.confirmed.sum()); pooled = df[(df.regime == g) & df.arm.isin(["hpp", "de"])].pivot_table(index=["budget", "demand", "duration", "delay", "rep"], columns="arm", values="detected")
    P(f"{g}: {c}/{n} cells confirmed ({'CONFIRMED regime' if c >= min(3, n) else 'NOT confirmed'}); pooled hpp - de detection {f3(boot(pooled.hpp - pooled.de))}; new labels: " + "; ".join(f"{k} {v}" for k, v in s.label.value_counts().items()))
open(sys.argv[2], "w").write("\n".join(out) + "\n")
