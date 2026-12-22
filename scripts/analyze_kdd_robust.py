"""Protocol 12 Part A analysis (docs/kdd_robust_protocol.md amendment 1). Usage: misspec2.csv out.txt. Paired bootstrap (4,000 resamples, seed 1) of hpp(n_hat = r n) minus DE-CuSum.
Excess cost: streams regenerated from the recorded seeds (as in analyze_kdd_deadline.py)."""
import sys, numpy as np, pandas as pd
from shiftlab.kdd.burst import StreamSpec, make_stream, EPS
d = pd.read_csv(sys.argv[1]); rng = np.random.default_rng(1); out = []; n = 2400
def P(s): print(s); out.append(s)
P(f"rows {len(d)}; budget violations {int(d.viol.sum())}; pre-onset alarms: hpp {d[d.arm=='hpp'].pre_alarm.mean():.4f}, de {d[d.arm=='de'].pre_alarm.mean():.4f}")
h = d[d.scenario == "benign_then_harm"].copy(); det = (h.detected == 1).to_numpy(); lag = h.lag.to_numpy()
for D in (200, 400, 800): h[f"det{D}"] = (det & (lag <= D)).astype(int)
h["rmst"] = np.minimum(lag, 800)  # restricted mean detection time up to 800 events after onset
cache = {}
def exc(r):
    k = (r.seed)
    if k not in cache: cache[k] = make_stream(StreamSpec(r.scenario, family="A", harm="strong"), int(r.seed)).cost
    z = cache[k]; o = int(r.onset_idx); end = n - 1 if r.alarm < 0 else min(int(r.alarm), n - 1); return float(np.clip(z[o:end + 1] - EPS, 0, None).sum())
h["excess"] = [exc(r) for r in h.itertuples()]
def boot(x, B=4000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
f = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f},{t[2]:+.3f}]"
mets = ["detected", "det200", "det400", "det800", "rmst", "excess", "rem_at_onset", "exh_before_onset", "exhausted"]
P("\n## benign_then_harm: later episode. hpp(n_hat = r n) minus DE-CuSum (paired), by delay mechanism and r. rmst/excess in events / cost units (negative = hpp better)")
for m in h.mech.unique():
    for r in sorted(h.ratio.unique()):
        g = h[(h.mech == m) & (h.ratio == r)]; w = {k: g.pivot_table(index="rep", columns="arm", values=k) for k in mets}
        a = g[g.arm == "hpp"]
        P(f"{m:12s} r={r:<4}: hpp det {a.detected.mean():.3f} rem@onset {a.rem_at_onset.mean():.3f} exh<onset {a.exh_before_onset.mean():.3f} | diff vs DE: " + "; ".join(f"{k} {f(boot(w[k]['hpp'] - w[k]['de']))}" for k in ("detected", "det800", "rmst", "excess", "rem_at_onset")))
b = d[d.scenario == "benign_burst"]
P("\n## benign_burst: budget exhaustion (share of paths), hpp(n_hat = r n) and DE-CuSum")
for m in b.mech.unique():
    P(f"{m:12s}: " + "; ".join(f"r={r}: hpp {b[(b.mech==m)&(b.ratio==r)&(b.arm=='hpp')].exhausted.mean():.3f}" for r in sorted(b.ratio.unique())) + f"; de {b[(b.mech==m)&(b.arm=='de')].exhausted.mean():.3f}")
P("\n## Range of r where the later-detection interval vs DE-CuSum stays above 0 (per mechanism)")
for m in h.mech.unique():
    ok = []
    for r in sorted(h.ratio.unique()):
        g = h[(h.mech == m) & (h.ratio == r)]; w = g.pivot_table(index="rep", columns="arm", values="detected"); lo = boot(w["hpp"] - w["de"])[1]; ok.append((r, lo > 0))
    P(f"{m:12s}: " + ", ".join(f"r={r}:{'yes' if v else 'no'}" for r, v in ok))
open(sys.argv[2], "w").write("\n".join(out) + "\n")
