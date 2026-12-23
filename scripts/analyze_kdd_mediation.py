import numpy as np, pandas as pd
R = "artifacts/kdd_raw/"; rng = np.random.default_rng(1)
h = pd.read_csv(R + "hpp.csv.gz"); LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
g = h[h.scenario.isin(LATE) & h.arm.isin(["hpp", "de"]) & h.rem_at_onset.notna()].copy(); g["bin"] = np.minimum((g.rem_at_onset * 10).astype(int), 9)
ov = g[g.arm == "hpp"].detected.mean() - g[g.arm == "de"].detected.mean(); print("26a overall hpp - de later detection %.3f (paths hpp %d, de %d)" % (ov, (g.arm == "hpp").sum(), (g.arm == "de").sum()))
rows = []
for b, x in g.groupby("bin"):
    a, d = x[x.arm == "hpp"], x[x.arm == "de"]; print(f"  bin {b/10:.1f}-{(b+1)/10:.1f}: hpp n={len(a)} det {a.detected.mean():.3f} | de n={len(d)} det {d.detected.mean():.3f}")
    if len(a) >= 50 and len(d) >= 50: rows.append((b, len(a) + len(d), a.detected.mean() - d.detected.mean()))
w = np.array([r[1] for r in rows], float); df = np.array([r[2] for r in rows]); wm = float((w * df).sum() / w.sum()); print("26a within-bin weighted mean difference %.3f over %d bins with common support; share explained %.2f; H-M1 %s" % (wm, len(rows), 1 - wm / ov, "MET" if abs(wm) <= 0.02 else "NOT MET"))
c = pd.read_csv(R + "p15_chron.csv.gz"); c = c[(c["null"] == 0) & c.arm.isin(["hpp@sr", "de_cusum@sr"])]
p = c.pivot_table(index=["task", "delay", "budget", "rep"], columns="arm", values=["nat_alarm", "exhausted"]); sel = p[p["exhausted"]["de_cusum@sr"] == 1]; x = (sel["nat_alarm"]["hpp@sr"] - sel["nat_alarm"]["de_cusum@sr"]); per = x.groupby(level="task").mean(); v = per.values
B = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(10000)] if len(v) else [np.nan]
print("26b runs where DE exhausted: %d runs over %d tasks of %d; hpp - de detection %.3f (run-weighted) / %.3f (task-weighted) [%.3f,%.3f]; H-M2 %s" % (len(x), len(v), p.index.get_level_values("task").nunique(), x.mean(), v.mean(), np.percentile(B, 2.5), np.percentile(B, 97.5), "MET" if x.mean() >= 0.10 else "NOT MET"))
print("   per task:", {k: round(float(a), 3) for k, a in per.items()})
