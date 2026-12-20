"""Phase 5 analysis (docs/kdd_realdelay_protocol.md). Usage: CSV OUT.md"""
import sys
import numpy as np, pandas as pd
from scipy.stats import beta
d = pd.read_csv(sys.argv[1])
d["domain"] = np.where(d.ds == "c5b", d.task.str.split(":").str[0], d.ds)
d["det"] = (d.alarm >= 0).astype(int)
out = ["# Phase 5 results: imposed-delay replay on frozen real streams (seeds 85,000,000+, drain=True; delays are IMPOSED, not historical release times)", f"rows {len(d)}; budget violations {int(d.viol.sum())}", ""]
ff = d[(d.arm == "full_feedback@sr")]
inf = sorted(set(ff[(ff.delay == 0) & (ff.det == 1)].task)); out += [f"Informative tasks (full feedback alarms at delay 0): {len(inf)} of {ff.task.nunique()}: " + ", ".join(inf), ""]
alt = ff[ff.delay > 0].groupby("task").det.apply(list); out += ["Full-feedback verdict by delay (0/25/100): " + "; ".join(f"{t}:{''.join(str(int(x)) for x in ff[(ff.task == t)].sort_values('delay').det)}" for t in sorted(ff.task.unique())), ""]
R = d[(d.null == 0) & d.task.isin(inf) & (d.arm != "full_feedback@sr")]
out += ["## Alarm probability by domain (informative tasks only; mean over tasks and budgets 10%/20%)", "", "| domain | #tasks | arm | delay 0 | delay 25 | delay 100 | change 0->100 |", "|---|---|---|---|---|---|---|"]
chg = {}
for dom, g in R[R.budget.isin([0.10, 0.20])].groupby("domain"):
    nt = g.task.nunique()
    for arm, h in g.groupby("arm"):
        m = h.groupby("delay").det.mean(); chg[(dom, arm)] = m[100] - m[0]
        out.append(f"| {dom} | {nt} | {arm} | {m[0]:.3f} | {m[25]:.3f} | {m[100]:.3f} | {m[100]-m[0]:+.3f} |")
doms = sorted({k[0] for k in chg}); ok_mix = [x for x in doms if chg[(x, "de_cusum@mix")] < chg[(x, "v2@sr")]]; ok_sr = [x for x in doms if chg[(x, "de_cusum@mix")] < chg[(x, "de_cusum@sr")]]
both = [x for x in doms if x in ok_mix and x in ok_sr]
out += ["", f"H-R1: de_cusum@mix loses more (delay 0 -> 100) than v2@sr in {len(ok_mix)} of {len(doms)} informative domains ({', '.join(ok_mix) or 'none'}); than de_cusum@sr in {len(ok_sr)} ({', '.join(ok_sr) or 'none'}); both: {len(both)}. Success threshold (>=2 domains vs v2@sr): {'MET' if len(ok_mix) >= 2 else 'NOT MET'}.", ""]
out += ["## Per task (budget 10%): alarm probability at delay 0 / 25 / 100 and median first alarm among alarmed runs", "", "| task | arm | P(alarm) d0/d25/d100 | median alarm d0/d25/d100 |", "|---|---|---|---|"]
for t in inf:
    for arm in ("de_cusum@mix", "de_cusum@sr", "v2@sr", "fixed_reserve@sr", "paced_gate@sr"):
        h = R[(R.task == t) & (R.arm == arm) & (R.budget == 0.10)]
        p = [h[h.delay == x].det.mean() for x in (0, 25, 100)]; md = [h[(h.delay == x) & (h.det == 1)].alarm.median() for x in (0, 25, 100)]
        out.append(f"| {t} | {arm} | {p[0]:.2f}/{p[1]:.2f}/{p[2]:.2f} | " + "/".join("-" if np.isnan(x) else f"{x:.0f}" for x in md) + " |")
out += ["", "## Exhaustion and spend (informative tasks, delay 25, budget 10%)", "", "| arm | exhausted share | spent/budget | pending at stop |", "|---|---|---|---|"]
for arm, h in R[(R.delay == 25) & (R.budget == 0.10)].groupby("arm"): out.append(f"| {arm} | {h.exhausted.mean():.3f} | {(h.spent/h.budget_total).mean():.3f} | {h.pending.mean():.1f} |")
N = d[(d.null == 1)]; out += ["", "## Sign-flipped nulls (delay 25; 23 tasks x 20 reps x 3 budgets per arm)", "", "| arm | alarms | paths | CP upper (95%) |", "|---|---|---|---|"]
for arm, h in N.groupby("arm"):
    k, n = int(h.det.sum()), len(h); u = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k); out.append(f"| {arm} | {k} | {n} | {u:.4f} |")
C = d[(d.null == 0) & ~d.task.isin(inf) & (d.arm != "full_feedback@sr")]; out += ["", "## Uninformative controls (full feedback never alarms at delay 0): any capped-arm alarms", "", f"{int(C.det.sum())} alarms in {len(C)} runs over {C.task.nunique()} tasks."]
open(sys.argv[2], "w").write("\n".join(out) + "\n"); print("\n".join(out))
