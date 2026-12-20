"""T02: regenerate principal Phase 2 numbers from the raw archive and check bookkeeping invariants."""
import pandas as pd, numpy as np
d = pd.read_csv("artifacts/kdd_raw/ablate_confirm.csv.gz"); out = []
def P(s): print(s); out.append(s)
P(f"rows {len(d)}; arms {sorted(d.arm.unique())}; cells {d.groupby(['scenario','harm','onset','delay','budget']).ngroups}")
cap = d[d.arm != "full_feedback"]
P(f"budget violations (capped arms): {int(cap.viol.sum())}; max spent_frac {cap.spent_frac.max():.6f}")
P(f"spent_frac > 1+1e-9: {int((cap.spent_frac > 1 + 1e-9).sum())}")
# pending <= requested; released = requested - pending >= 0
P(f"pending > requested: {int((d.pending > d.requested).sum())}; negative pending: {int((d.pending < 0).sum())}")
# every arm sees the same replicate set
cnt = d.groupby(["scenario","harm","onset","delay","budget","rep"]).arm.nunique()
P(f"replicates missing an arm: {int((cnt != d.arm.nunique()).sum())}")
# stable null: no onset -> detections must be 0 by definition; false alarms count
sn = d[d.scenario == "stable_null"]; P(f"stable_null detected (must be 0): {int(sn.detected.sum())}; false alarms {int(sn.false_alarm.sum())} of {len(sn)}")
# pooled detection (harmful_burst) and benign exhaustion
hb = d[d.scenario == "harmful_burst"].groupby("arm").detected.mean(); P("pooled harmful_burst detection: " + ", ".join(f"{k} {v:.3f}" for k, v in hb.items()))
bb = d[(d.scenario == "benign_burst") & d.delay.isin([25,100,200])].groupby("arm").exhausted.mean(); P("benign exhaustion delays 25-200 (all budgets): " + ", ".join(f"{k} {v:.3f}" for k, v in bb.items()))
b10 = d[(d.scenario == "benign_burst") & d.delay.isin([25,100,200]) & (d.budget == .1)].groupby("arm").exhausted.mean(); P("benign exhaustion 10% budget: " + ", ".join(f"{k} {v:.3f}" for k, v in b10.items()))
# pooled over ALL panel scenarios with onset (what the docs' 'pooled detection' table used?)
al = d[d.scenario.isin(["harmful_burst","transient_harmful_burst"])].groupby("arm").detected.mean(); P("pooled harmful+transient detection: " + ", ".join(f"{k} {v:.3f}" for k, v in al.items()))
# detection implies alarm after onset; lag for undetected is censored (>=0)
P(f"negative lag among detected: {int(((d.detected == 1) & (d.lag < 0)).sum())}")
open("docs/kdd_audit_t02_raw.txt", "w").write("\n".join(out) + "\n")
# Reproduce the docs/kdd_delay2_results.md Pareto table (harmful strong, delays 25-200, budgets 10/20%)
DOC = {"de": (.469, .253, .687, 28.7, 712), "de_pa": (.421, .833, .875, 21.0, 600), "v2": (.465, .104, .666, 25.2, 860), "v2_noburst": (.466, .102, .666, 25.1, 862),
       "v2_nopause": (.442, .544, .854, 19.2, 938), "v2_pa": (.449, .541, .851, 19.2, 931), "fixed_reserve": (.536, .787, .802, 23.3, 756),
       "paced_gate": (.324, .203, .790, 14.7, 1054), "full_feedback": (.730, 0.0, 1.197, 44.4, 600)}
sel = lambda sc, hm=True: d[(d.scenario == sc) & ((d.harm == "strong") if hm else True) & d.delay.isin([25,100,200]) & d.budget.isin([.1,.2])]
bad = 0
for a, ref in DOC.items():
    h = sel("harmful_burst")[lambda x: x.arm == a]; b = sel("benign_burst")[lambda x: x.arm == a]
    mine = (h.detected.mean(), b.exhausted.mean(), h.spent_frac.mean(), h.pending.mean(), h.lag.median())
    ok = all(abs(m - r) <= (0.0006 if i < 3 else 0.06 if i == 3 else 0.6) for i, (m, r) in enumerate(zip(mine, ref)))
    bad += not ok; P(f"{a:14s} mine det {mine[0]:.3f} exh {mine[1]:.3f} spend {mine[2]:.3f} pend {mine[3]:.1f} lag {mine[4]:.0f} | doc {ref} | {'MATCH' if ok else 'MISMATCH'}")
P(f"table mismatches: {bad}")
open("docs/kdd_audit_t02_raw.txt", "w").write("\n".join(out) + "\n")
