"""U02: exact horizon correction for archives that store the alarm index. A path whose alarm index is >= the horizon (a label revealed after the horizon under drain) counts as no detection.
Verified equal to a full re-run on the 180,000 protocol-4 rows (0 mismatches; alarm, exhaustion and budget at onset identical). Usage: IN.csv.gz OUT.csv.gz [n=2400]"""
import sys
import pandas as pd
d = pd.read_csv(sys.argv[1]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 2400; late = d.alarm >= n
d["detected_uncorrected"] = d.detected; d.loc[late, "detected"] = 0
for c in ("ep1", "ep2"):
    if c in d: d.loc[late & d[c].notna(), c] = 0
print(f"{int(late.sum())} of {int((d.alarm >= 0).sum())} alarms at or after the horizon; detection mean {d.detected_uncorrected.mean():.4f} -> {d.detected.mean():.4f}")
d.to_csv(sys.argv[2], index=False)
