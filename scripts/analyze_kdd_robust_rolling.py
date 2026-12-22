"""Amendment 2 analysis: rolling-horizon HPP vs DE-CuSum and hpp(r=1) (paired by seed). Usage: misspec2.csv misspec3.csv out.txt."""
import sys, numpy as np, pandas as pd
a = pd.read_csv(sys.argv[1]); b = pd.read_csv(sys.argv[2]); rng = np.random.default_rng(1); out = []
def P(s): print(s); out.append(s)
def boot(x, B=4000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; m = x[rng.integers(0, len(x), (B, len(x)))].mean(1); return x.mean(), *np.percentile(m, [2.5, 97.5])
f = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f},{t[2]:+.3f}]"
P(f"misspec3 rows {len(b)}; budget violations {int(b.viol.sum())}; pre-onset alarm rate {b.pre_alarm.mean():.4f}")
ref = a[(a.ratio == 1.0)]; ok = []
P("\nbenign_then_harm: rolling-horizon HPP minus DE-CuSum / minus hpp(r=1), paired by seed")
for m in b.mech.unique():
    r = b[(b.scenario == "benign_then_harm") & (b.mech == m)].set_index("seed"); de = ref[(ref.scenario == "benign_then_harm") & (ref.mech == m) & (ref.arm == "de")].set_index("seed"); hp = ref[(ref.scenario == "benign_then_harm") & (ref.mech == m) & (ref.arm == "hpp")].set_index("seed")
    dd = boot(r.detected - de.detected.reindex(r.index)); dh = boot(r.detected - hp.detected.reindex(r.index)); ok.append(dd[1] > 0)
    P(f"  {m:12s}: det {r.detected.mean():.3f} rem@onset {r.rem_at_onset.mean():.3f} | vs DE {f(dd)} | vs hpp(r=1) {f(dh)}")
P("\nbenign_burst exhaustion: rolling / hpp(r=1) / DE-CuSum")
ok2 = []
for m in b.mech.unique():
    r = b[(b.scenario == "benign_burst") & (b.mech == m)].exhausted.mean(); hp = ref[(ref.scenario == "benign_burst") & (ref.mech == m) & (ref.arm == "hpp")].exhausted.mean(); de = ref[(ref.scenario == "benign_burst") & (ref.mech == m) & (ref.arm == "de")].exhausted.mean()
    ok2.append(r <= hp + 0.10); P(f"  {m:12s}: {r:.3f} / {hp:.3f} / {de:.3f}")
P(f"\nfrozen criterion: detection interval above 0 vs DE under all four mechanisms: {all(ok)}; exhaustion <= hpp(r=1) + 0.10 under all four: {all(ok2)} -> variant {'INCLUDED' if all(ok) and all(ok2) else 'NOT included; state the known-horizon requirement'}")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
