"""Protocol 7 analysis (Amendments 3-4). Usage: criteo_w7.csv. H-K1 cluster bootstrap over campaigns; H-K3 violations and false alarms."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1)
print("rows", len(d), "tasks", d.task.nunique(), "campaigns", d.campaign.nunique(), "natural reps", sorted(d[d["null"] == 0].rep.unique()), "null reps", sorted(d[d["null"] == 1].rep.unique()))
print("budget violations", int(d.viol.sum()))
nat = d[d["null"] == 0]
def cp(k, n): return 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1), 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
print("\nH-K1 remaining budget at prefix end, hpp - de_cusum (campaign-cluster bootstrap, 10,000 resamples)")
for timing in ("fixed", "actual"):
    for b in (0.05, 0.10):
        g = nat[(nat.timing == timing) & (nat.budget == b)]
        p = g.pivot_table(index=["campaign", "task", "rep"], columns="arm", values="rem_at_prefix_end")
        x = (p.hpp - p.de_cusum).dropna(); per = x.groupby(level="campaign").mean(); idx = rng.integers(0, len(per), (10000, len(per))); m = per.values[idx].mean(1)
        print(f"  {timing:6s} budget {b:.2f}: {x.mean():+.4f} [{np.percentile(m,2.5):+.4f},{np.percentile(m,97.5):+.4f}] (campaigns {len(per)}, pairs {len(x)}); mean left hpp {p.hpp.mean():.3f} de {p.de_cusum.mean():.3f} reserve {p.fixed_reserve.mean():.3f} accel {p.hpp_accel.mean():.3f}")
print("\nH-K3 prefix false alarms (pre_alarm) and null-stream alarms per arm")
for arm in d.arm.unique():
    for lab, g in (("natural prefix", nat[nat.arm == arm]), ("sign-flipped null", d[(d["null"] == 1) & (d.arm == arm)])):
        k = int(g.pre_alarm.sum()) if lab == "natural prefix" else int((g.alarm >= 0).sum()); lo, hi = cp(k, len(g)); print(f"  {arm:14s} {lab:18s} {k}/{len(g)}  CP upper {hi:.4f}")
print("\nNatural-stream alarm rate after the prefix per arm (descriptive; full-feedback zero-delay alarms on 0/200 tasks)")
print(nat.groupby(["timing", "arm"]).nat_alarm.mean().round(4).to_string())
print("\nBy variant (fixed timing, budget 0.10): hpp - de_cusum remaining budget")
g = nat[(nat.timing == "fixed") & (nat.budget == 0.10)].pivot_table(index=["variant", "task", "rep"], columns="arm", values="rem_at_prefix_end"); print((g.hpp - g.de_cusum).groupby(level="variant").mean().round(4).to_string())
print("prefix exhaustion rate per arm (fixed, 0.10):", nat[(nat.timing == "fixed") & (nat.budget == 0.10)].groupby("arm").exh_pre.mean().round(4).to_dict())
