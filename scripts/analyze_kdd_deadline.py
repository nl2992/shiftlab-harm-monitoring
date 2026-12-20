"""U07: deadline-based and operational metrics from the corrected protocol-4 archive (artifacts/kdd_raw/hpp.csv.gz). Usage: [out.txt].
Streams are regenerated from the archived seeds (89,400,000 + 1000*cell + rep) to compute the cumulative excess cost before the alarm; paired percentile bootstrap, 10,000 resamples, seed 1."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import run_kdd_hpp as H
from shiftlab.kdd.burst import StreamSpec, make_stream, EPS
rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
df = pd.read_csv("artifacts/kdd_raw/hpp.csv.gz"); cid = {}
for i, c in enumerate(H.CELLS): cid[(c["family"], c["scenario"], c["onset"], c["delay"], c["budget"])] = i
df["cell"] = [cid[k] for k in zip(df.family, df.scenario, df.onset, df.delay, df.budget)]
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]; D3 = [25, 100, 200]; B2 = [.1, .2]
sub = df[(df.scenario.isin(LATE + ["harmful_burst"])) & df.delay.isin(D3) & df.budget.isin(B2) & df.arm.isin(["hpp", "de", "v2", "de_tuned"])].copy()
n = 2400; on = sub.onset_idx.to_numpy(); al = sub.alarm.to_numpy(); det = (sub.detected == 1).to_numpy(); lagv = np.where(det, al - on, n - on)
for D in (200, 400, 800): sub[f"det{D}"] = (det & (lagv <= D)).astype(int)
sub["rmst"] = lagv  # harm persists to the end of the horizon in these scenarios
cost = {}
def exc(row):
    k = (row.family, row.scenario, row.onset, row.delay, row.budget, row.rep)
    key = (row.cell, row.rep)
    if key not in cost:
        c = H.CELLS[row.cell]; spec = StreamSpec(c["scenario"], family=c["family"], harm="strong", onset_frac=c["onset"]); cost[key] = make_stream(spec, H.BASE + 1000 * row.cell + row.rep).cost
    z = cost[key]; o = int(row.onset_idx); end = n - 1 if row.alarm < 0 else min(int(row.alarm), n - 1)
    return float(np.clip(z[o:end + 1] - EPS, 0, None).sum())
sub["excess"] = [exc(r) for r in sub.itertuples()]
key = ["family", "scenario", "onset", "delay", "budget", "rep"]
def boot(x, B=10000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(B)]); return x.mean(), *np.percentile(m, [2.5, 97.5])
f3 = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f},{t[2]:+.3f}]"
mets = ["detected", "det200", "det400", "det800", "rmst", "excess", "rem_at_onset", "exhausted"]
for fam in ("A", "C"):
    for grp, sc in (("harmful burst (single episode)", ["harmful_burst"]), ("later episode after benign bursts", LATE)):
        g = sub[(sub.family == fam) & sub.scenario.isin(sc)]
        P(f"\n## Family {fam}, {grp}: n pairs per contrast {g[g.arm=='hpp'].shape[0]}")
        P("arm means: " + "; ".join(f"{a}: " + ", ".join(f"{m} {g[g.arm==a][m].mean():.3f}" for m in ("detected", "det200", "det400", "det800", "rmst", "excess")) for a in ("hpp", "de", "v2", "de_tuned")))
        for ref in ("de", "v2"):
            w = {m: g.pivot_table(index=key, columns="arm", values=m) for m in mets}
            P(f"hpp - {ref}: " + "; ".join(f"{m} {f3(boot(w[m]['hpp'] - w[m][ref]))}" for m in mets))
open("docs/kdd_deadline_raw.txt", "w").write("\n".join(out) + "\n")
