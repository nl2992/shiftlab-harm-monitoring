"""Protocol 4 archive (hpp.csv.gz): per-delay and per-comparator tables and deadline view quoted in the paper. Paired bootstrap 95%, 5,000 resamples, seed 1."""
import numpy as np, pandas as pd
d = pd.read_csv("artifacts/kdd_raw/hpp.csv.gz"); rng = np.random.default_rng(1); key = ["family", "scenario", "onset", "delay", "budget", "rep"]
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]; D3 = [25, 100, 200]
def boot(x): x = np.asarray(x, float); x = x[~np.isnan(x)]; m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(5000)]; return f"{x.mean():+.3f} [{np.percentile(m,2.5):+.3f},{np.percentile(m,97.5):+.3f}]"
def diff(sub, col, a, b): w = sub.pivot_table(index=key, columns="arm", values=col); return boot(w[a] - w[b])
for fam in "AC":
    f = d[d.family == fam]; late = f[f.scenario.isin(LATE) & f.delay.isin(D3) & f.budget.isin([.1, .2])]; ben = f[(f.scenario == "benign_burst") & (f.budget == .1) & f.delay.isin(D3)]
    print(f"## family {fam}")
    for dl in D3: print(f" later-episode detection hpp-de delay {dl}: {diff(late[late.delay == dl], 'detected', 'hpp', 'de')}")
    for b in ("v2", "de_tuned", "fixed_reserve"): print(f" later-episode detection hpp-{b}: {diff(late, 'detected', 'hpp', b)}")
    print(f" benign exhaustion hpp-v2: {diff(ben, 'exhausted', 'hpp', 'v2')}")
    print(" benign-burst exhaustion at 10% by delay (de / hpp): " + "; ".join(f"{dl}: {ben[(ben.delay==dl)&(ben.arm=='de')].exhausted.mean():.3f}/{ben[(ben.delay==dl)&(ben.arm=='hpp')].exhausted.mean():.3f}" for dl in D3) + f"; pooled 25-200: {ben[ben.arm=='de'].exhausted.mean():.3f}/{ben[ben.arm=='hpp'].exhausted.mean():.3f}")
    allb = f[(f.scenario == "benign_burst") & (f.budget == .1)]; print(f" benign-burst exhaustion at 10%, delays 0-200 pooled (de / hpp): {allb[allb.arm=='de'].exhausted.mean():.3f}/{allb[allb.arm=='hpp'].exhausted.mean():.3f}")
    for nm, sub in (("later", late), ("single", f[(f.scenario == "harmful_burst") & f.delay.isin(D3) & f.budget.isin([.1, .2])])):
        s = sub[sub.arm.isin(["hpp", "de"])].copy(); s["w800"] = ((s.detected == 1) & (s.alarm - s.onset_idx <= 800)).astype(int); s["rm800"] = np.where(s.detected == 1, np.minimum(s.alarm - s.onset_idx, 800), 800)
        print(f" {nm}: detection within 800 events hpp-de {diff(s, 'w800', 'hpp', 'de')}; restricted mean detection time (cap 800) hpp-de {diff(s, 'rm800', 'hpp', 'de')}")
