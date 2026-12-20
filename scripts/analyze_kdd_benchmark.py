"""Summarise KDD dev benchmark paths -> docs CSV + markdown tables. Usage: analyze_kdd_benchmark.py paths.csv"""
import sys
from pathlib import Path
import pandas as pd

d = pd.read_csv(sys.argv[1])
keys = ["sweep", "family", "scenario", "budget", "rho1", "onset_frac", "harm", "arm"]
g = d.groupby(keys, dropna=False)
s = g.agg(n=("rep", "count"), detection=("detected", "mean"), false_alarm=("false_alarm", "mean"),
          delay=("delay", "mean"), exhausted=("exhausted", "mean"), coverage=("coverage", "mean"),
          spent_frac=("spent", "sum"), btot=("budget_total", "sum"), excess_harm=("excess_harm", "mean")).reset_index()
s["spent_frac"] = s.spent_frac / s.btot
s = s.drop(columns="btot")
s.to_csv("docs/kdd_dev_benchmark_summary.csv", index=False, float_format="%.4f")

def table(df, cols, title):
    out = [f"### {title}", "", "| arm | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append(f"| {r.arm} | " + " | ".join(f"{r[c]:.2f}" for c in cols) + " |")
    return "\n".join(out) + "\n"

md = ["# KDD dev benchmark: results (development seeds; exploratory, no claims)", "",
      "Protocol `kdd_dev_benchmark_protocol.md`. 100 paired reps per cell, seeds 70000000 + 1000*cell + rep. "
      "Detection counts alarms at or after onset; delay is mean censored delay (n - onset if undetected).", ""]
m = s[s.sweep == "main"]
for fam in "AB":
    for r in (0.05, 0.10, 0.20):
        for sc in ("harmful_burst", "silent_deterioration", "transient_harmful_burst", "recurring_bursts", "gradual_deterioration"):
            x = m[(m.family == fam) & (m.budget == r) & (m.scenario == sc)]
            md.append(table(x, ["detection", "delay", "coverage", "exhausted", "spent_frac", "excess_harm"], f"family {fam}, {sc}, r={r}"))
        x = m[(m.family == fam) & (m.budget == r) & (m.scenario.isin(["stable_null", "benign_burst"]))]
        x = x.assign(arm=x.scenario.str[:6] + ":" + x.arm)
        md.append(table(x, ["false_alarm", "exhausted", "coverage", "spent_frac"], f"family {fam}, nulls, r={r}"))
for sw in ("onset", "rho1", "harm"):
    x = s[s.sweep == sw]
    for key, grp in x.groupby(["onset_frac", "rho1", "harm"]):
        md.append(table(grp, ["detection", "delay", "coverage", "exhausted", "excess_harm"], f"sweep {sw}: onset={key[0]}, rho1={key[1]}, harm={key[2]} (A, r=0.10)"))
Path("docs/kdd_dev_benchmark_results.md").write_text("\n".join(md))
print(len(s), "cells summarised")
