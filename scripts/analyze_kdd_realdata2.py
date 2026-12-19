"""Summarise C5b / C4b real-data runs. Usage: analyze_kdd_realdata2.py RUN.csv FACTS.json TITLE OUT.md"""
import sys, json
import numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); facts = json.load(open(sys.argv[2])); title = sys.argv[3]
alt = d[d["null"] == 0]; nul = d[d["null"] == 1]; ff = alt[alt.arm == "full_feedback@mix"].set_index("task").alarm
out = [f"# {title}", "", f"Hard-budget violations (spent > budget, capped arms): {int(((d.arm != 'full_feedback@mix') & (d.spent > d.budget_total + 1e-9)).sum())} in {len(d)} rows.", "",
       "Facts (outcome-free): " + "; ".join(f"{k}: {v['events']} events, {v['disagreements']} disagreements ({v['rate']})" for k, v in facts.items() if isinstance(v, dict)), "",
       "## Full-feedback verdict (mix engine, eps 0.1; informative = alarms)", "", "| task | full feedback alarm event |", "|---|---|"]
for t, a in ff.items(): out.append(f"| {t} | {'none' if a < 0 else int(a)} |")
out += ["", "## Capped arms: alarm probability / median first-alarm event / mean labels at budget 0.05 / 0.10 / 0.20", "", "| task | arm | alarm prob | median alarm event | mean labels |", "|---|---|---|---|---|"]
for t in ff.index:
    for arm in [a for a in alt.arm.unique() if a != "full_feedback@mix"]:
        g = alt[(alt.task == t) & (alt.arm == arm)]; cells = []
        for b in (0.05, 0.10, 0.20):
            x = g[g.budget == b]; al = x[x.alarm >= 0]
            cells.append((f"{(x.alarm >= 0).mean():.2f}", f"{int(al.alarm.median())}" if len(al) else "-", f"{x.spent.mean():.0f}"))
        out.append(f"| {t} | {arm} | " + " / ".join(c[0] for c in cells) + " | " + " / ".join(c[1] for c in cells) + " | " + " / ".join(c[2] for c in cells) + " |")
out += ["", "## Sign-flipped null (mean cost below eps): alarms per arm", "", "| arm | alarms / streams |", "|---|---|"]
for arm, g in nul.groupby("arm"): out.append(f"| {arm} | {int((g.alarm >= 0).sum())} / {len(g)} |")
open(sys.argv[4], "w").write("\n".join(out) + "\n"); print("\n".join(out))
