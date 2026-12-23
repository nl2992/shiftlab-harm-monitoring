"""Paired HPP - DE-CuSum later-episode detection by assumed-horizon ratio r (archive robust_misspec2.csv.gz, Protocol 12 cells). Post-hoc pairing of existing archive; no new runs."""
import numpy as np, pandas as pd
d = pd.read_csv("artifacts/kdd_raw/robust_misspec2.csv.gz"); d = d[d.scenario == "benign_then_harm"]; rng = np.random.default_rng(1)
p = d.pivot_table(index=["mech", "ratio", "rep"], columns="arm", values="detected"); df = p.hpp - p.de
print("HPP - DE later-episode detection (benign_then_harm, n=200 paths per cell, paired bootstrap 95%)")
for (m, r), g in df.groupby(level=["mech", "ratio"]):
    v = g.values; b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(5000)]
    print(f"{m:12s} r={r:<4} diff {v.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]")
pm = df.groupby(level=["ratio", "rep"]).mean()
print("pooled over mechanisms:")
for r, g in pm.groupby(level="ratio"):
    v = g.values; b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(5000)]; print(f"r={r:<4} diff {v.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]")
