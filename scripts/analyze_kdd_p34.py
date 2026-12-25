"""Protocol 34 analysis. Usage: tune DEV.csv (writes docs/kdd_p34_tuned.json) | held HELD.csv | real REAL.csv"""
import json, sys, numpy as np, pandas as pd
rng = np.random.default_rng(1); mode = sys.argv[1]; d = pd.read_csv(sys.argv[2]); T = "docs/kdd_p34_tuned.json"
def ci(v):
    x = np.asarray(v, float); m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), len(x)
if mode == "tune":
    r = d[d.arm.str.startswith("res|")].groupby("arm").detected.mean().sort_values(ascending=False); print(r.round(4).to_string())
    best = r.index[0]; _, f, rel = best.split("|"); json.dump(dict(arm=best, reserve_frac=float(f), release_frac=float(rel), dev_detection=float(r.iloc[0])), open(T, "w")); print("TUNED", best)
elif mode == "held":
    tuned = json.load(open(T))["arm"]; keys = ["family", "onset_frac", "benign_len", "budget", "mech", "mean"]
    print("rows", len(d), "violations", int(d.viol.sum()), "tuned", tuned)
    c = d.groupby(keys + ["arm"]).detected.mean().unstack("arm").reset_index(); res = [a for a in c.columns if str(a).startswith("res|")]
    c["d_tuned"] = c.hpp - c[tuned]; c["hind"] = c[res].max(axis=1); c["d_hind"] = c.hpp - c.hind; c["d_de"] = c.hpp - c.de
    def fam(sub, col): return np.mean([ci(sub[sub.family == f][col])[0] for f in "AC"])
    print("\nH-T1 pooled over burst cells (len 600,1000) at budgets 5%,10%: HPP minus tuned reserve")
    s1 = c[(c.benign_len > 0) & c.budget.isin([0.05, 0.10])]; ok1 = True
    for f in "AC":
        r = ci(s1[s1.family == f].d_tuned); ok1 &= r[1] > 0; print(f"  family {f}: %+.3f [%+.3f,%+.3f] cells %d" % r)
    print("H-T2 all cells: " + " | ".join(f"{f}: %+.3f [%+.3f,%+.3f]" % ci(c[c.family == f].d_tuned)[:3] for f in "AC")); ok2 = all(ci(c[c.family == f].d_tuned)[1] > -0.02 for f in "AC")
    print("H-T3 vs hindsight reserve: " + " | ".join(f"{f}: %+.3f [%+.3f,%+.3f]" % ci(c[c.family == f].d_hind)[:3] for f in "AC")); ok3 = all(ci(c[c.family == f].d_hind)[1] > -0.05 for f in "AC")
    pre = d.groupby("arm").pre_alarm.mean(); ok4 = d.viol.sum() == 0 and pre.max() <= 0.01
    print("H-T4 max pre-onset alarm rate %.4f violations %d" % (pre.max(), d.viol.sum()))
    print("\nSecondary: by onset fraction and budget (HPP minus tuned | HPP minus DE | HPP minus hindsight)")
    for (o, b), g in c.groupby(["onset_frac", "budget"]): print(f"  onset {o:.2f} budget {b:.2f}: %+.3f | %+.3f | %+.3f" % (g.d_tuned.mean(), g.d_de.mean(), g.d_hind.mean()))
    print("  by burst length:", {int(L): round(g.d_tuned.mean(), 3) for L, g in c.groupby("benign_len")})
    allres = pd.concat([(c.hpp - c[a]) for a in res], axis=1); print("  fraction of cells x reserve settings with HPP ahead: %.3f; settings where pooled HPP minus reserve > 0: %d of %d" % ((allres > 0).values.mean(), int((allres.mean() > 0).sum()), len(res)))
    print("\nGates: H-T1 %s | H-T2 %s | H-T3 %s | H-T4 %s" % (ok1, ok2, ok3, ok4)); print("PROMOTE tuned-reserve statement:", bool(ok1 and ok2 and ok3 and ok4))
else:
    tuned = json.load(open(T))["arm"]; print("rows", len(d), "violations", int(d.viol.sum()), "tuned", tuned)
    p = d.pivot_table(index=["task", "budget", "m", "delay", "rep"], columns="arm", values="nat_alarm"); res = [a for a in p.columns if str(a).startswith("res|")]
    p["tun"] = p.hpp - p[tuned]; p["hind"] = p.hpp - p[res].max(axis=1)
    for (b, m), g in p.reset_index().groupby(["budget", "m"]):
        t = g.groupby("task").tun.mean(); u = g.groupby("task").apply(lambda h: (h.hpp - h.de).mean(), include_groups=False); print(f"  b={b:.2f} m={m}: HPP-tuned %+.3f [%+.3f,%+.3f] n=%d | HPP-DE %+.3f" % (*ci(t), u.mean()))
    hi = p.reset_index(); hi = hi[((hi.budget == 0.05) & hi.m.isin([2, 4])) | ((hi.budget == 0.10) & (hi.m == 2))]; print("high-demand pooled HPP-tuned: %+.3f [%+.3f,%+.3f] n=%d" % ci(hi.groupby("task").tun.mean()))
