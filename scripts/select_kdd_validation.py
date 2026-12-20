"""Apply the frozen selection score (docs/kdd_v1_protocol.md) to grid CSVs; print ranked configs."""
import sys
import pandas as pd

d = pd.concat([pd.read_csv(p) for p in sys.argv[1:]])
def score(g):
    h = g[g.scenario == "harmful_burst"]; b = g[g.scenario == "benign_burst"]
    n = g[g.scenario.isin(["benign_burst", "stable_null"])]
    return pd.Series(dict(det=h.detected.mean(), exh_benign=b.exhausted.mean(), fa_null=n.false_alarm.mean(),
        score=h.detected.mean() - 0.5 * b.exhausted.mean() - max(0, n.false_alarm.mean() - 0.05)))
r = d.groupby("arm").apply(score, include_groups=False).sort_values("score", ascending=False)
r["family"] = r.index.str.split("|").str[0]
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
print(r.groupby("family").head(3))
r.to_csv("docs/kdd_v1_validation_grid_scores.csv", float_format="%.4f")
