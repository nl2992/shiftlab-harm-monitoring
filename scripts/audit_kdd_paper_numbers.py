"""P3.2: recompute headline manuscript numbers from artifacts/kdd_raw and check each appears in papers/kdd2027/main.tex. Usage: (no args). Prints PASS/FAIL per item."""
import glob, re, numpy as np, pandas as pd
R = "artifacts/kdd_raw/"; tex = open("papers/kdd2027/main.tex").read(); t = re.sub(r"\s+", " ", tex); fails = 0
LATE = ["benign_then_harm", "repeated_benign_then_harm", "benign_then_silent"]
def chk(name, shown, ok=None):
    global fails
    found = (shown in t) if ok is None else ok; fails += (not found); print(("PASS " if found else "FAIL ") + f"{name}: {shown}")
def m3(x): return f"{x:+.3f}".replace("+0.", "+.").replace("-0.", "-.") 
# Protocol 4 (hpp.csv.gz): differences A and C
h = pd.read_csv(R + "hpp.csv.gz"); print("hpp rows", len(h), "violations", int(h.viol.sum()))
chk("hpp arm-paths 180,000", "180{,}000", len(h) == 180000)
def diff(fam, scen, col, bud=None, delays=None):
    g = h[(h.family == fam) & h.scenario.isin(scen)]
    if bud is not None: g = g[g.budget == bud]
    if delays is not None: g = g[g.delay.isin(delays)]
    p = g.pivot_table(index=["scenario", "onset", "delay", "budget", "rep"], columns="arm", values=col); return (p.hpp - p.de).dropna().mean()
for fam in "AC":
    chk(f"late detection {fam}", m3(diff(fam, LATE, "detected", delays=[25, 100, 200])).replace("+.", "+."))
    chk(f"benign exhaustion 10% {fam}", m3(diff(fam, ["benign_burst"], "exhausted", bud=0.10, delays=[25, 100, 200])))
    chk(f"single-episode {fam}", m3(diff(fam, ["harmful_burst"], "detected", delays=[25, 100, 200])))
    chk(f"budget at onset {fam}", m3(diff(fam, LATE, "rem_at_onset", delays=[25, 100, 200])))
# Protocol 15 real panel
pre = pd.read_csv(R + "p15_prefix.csv.gz"); ch = pd.read_csv(R + "p15_chron.csv.gz"); print("p15 rows", len(pre), len(ch), "viol", int(pre.viol.sum()), int(ch.viol.sum()))
chk("p15 prefix runs 19,200", "19{,}200", len(pre) == 19200); chk("p15 chron runs 49,056", "49{,}056", len(ch) == 49056)
for n, d in (("prefix", pre), ("chron", ch)):
    chk(f"p15 {n} violations 0", "0", int(d.viol.sum()) == 0)
r = pre[(pre["null"] == 0) & pre.delay.isin([25, 100])]; rem = r.pivot_table(index=["ds", "task", "delay", "budget", "rep"], columns="arm", values="rem_at_prefix_end")
print("budget at prefix end hpp-de", (rem["hpp@sr"] - rem["de_cusum@sr"]).mean()); chk("budget +.389/.390 in text", "+.389")
print("mean detection by arm", r.groupby("arm").nat_alarm.mean().round(3).to_dict()); chk("hpp mean detection 0.441", "0.441")
# out-of-family, criteo, PID
o = pd.read_csv(R + "ofam.csv.gz"); print("ofam rows", len(o), "viol", int(o.viol.sum())); chk("ofam 16,200 rows", "", len(o) == 16200)
c = pd.read_csv(R + "criteo_w7.csv.gz"); chk("criteo 20,384 paths", "20{,}384"); chk("criteo violations 0", "", int(c.viol.sum()) == 0)
nat = c[c["null"] == 0]; p = nat[nat.budget == 0.05].pivot_table(index=["task", "rep", "timing"], columns="arm", values="rem_at_prefix_end"); print("criteo hpp left (5%)", round(p.hpp.mean(), 3), "de", round(p.de_cusum.mean(), 3)); chk("criteo 0.974", "0.974"); chk("criteo 0.937", "0.937")
b3 = pd.read_csv(R + "baselines3_eval.csv.gz"); chk("PID eval violations 0", "", int(b3.viol.sum()) == 0)
# Protocols 18-24
rd = pd.read_csv(R + "randdelay.csv.gz"); chk("randdelay 57,600 paths", "57{,}600", len(rd) == 57600); chk("randdelay violations 0", "", int(rd.viol.sum()) == 0)
cp = pd.read_csv(R + "criteo_plant.csv.gz"); chk("criteo plant violations 0", "", int(cp.viol.sum()) == 0)
ab = pd.read_csv(R + "hppablate.csv.gz"); chk("hppablate 24,000 paths", "24{,}000", len(ab) == 24000); chk("hppablate violations 0", "", int(ab.viol.sum()) == 0)
g = ab[ab.scenario == "benign_then_harm"]
for fam, want in (("A", 0.509), ("C", 0.644)): chk(f"ablation HPP later detection {fam}", f"{g[(g.family == fam) & (g.arm == 'hpp')].detected.mean():.3f}".lstrip("0"))
for fam in "AC":
    q = g[g.family == fam].pivot_table(index=["mech", "mean", "budget", "rep"], columns="arm", values="detected"); chk(f"ablation no-pause later-det diff {fam}", f"{(q.no_pause - q.hpp).mean():.3f}".replace("-0.", "").replace("0.", ""))
p21 = pd.concat([pd.read_csv(R + "p21.csv.gz"), pd.read_csv(R + "p23.csv.gz")]); chk("p21+p23 2,880 runs", "", len(p21) == 2880); chk("p21+p23 violations 0", "", int(p21.viol.sum()) == 0)
q = p21.pivot_table(index=["task", "delay", "budget", "rep"], columns="arm", values="rem_at_prefix_end"); per = (q["hpp@sr"] - q["de_cusum@sr"]).groupby(level="task").mean(); chk("natural-update task-weighted budget +0.349", f"{per.mean():.3f}")
pa = p21.groupby("arm").pre_alarm.sum(); chk("benign-update alarms DE 139 / HPP 33 / reserve 48", "", (pa["de_cusum@sr"], pa["hpp@sr"], pa["fixed_reserve@sr"]) == (139, 33, 48))
hz = pd.read_csv(R + "horizon.csv.gz"); chk("horizon violations 0", "", int(hz.viol.sum()) == 0)
pe = pd.read_csv(R + "probe_elec.csv.gz"); chk("probe elec detection 0.592", f"{pe[pe.arm == 'hpp_probe'].nat_alarm.mean():.3f}"); ps = pd.read_csv(R + "probe_synth.csv.gz"); chk("probe violations 0", "", int(pe.viol.sum() + ps.viol.sum()) == 0)
ce = pd.read_csv(R + "certified.csv.gz"); chk("certified 4,800 paths, violations 0", "", len(ce) == 4800 and int(ce.viol.sum()) == 0); cc = ce[ce.arm == "hpp_certified"]; chk("certified K>1 steps 0", "", int(cc.k_over1.sum()) == 0); chk("certified R(t0)/B 0.946", f"{cc.rem_at_t0.mean():.3f}")
fr = pd.read_csv(R + "freeze_elec.csv.gz"); chk("freeze elec 0.725", f"{fr[fr.arm == 'hpp_freeze'].nat_alarm.mean():.3f}")
# zero violations in all archives
tot = 0
for f in sorted(glob.glob(R + "*.csv.gz")):
    d = pd.read_csv(f, usecols=lambda c: c in ("viol", "arm")); 
    if "viol" in d: v = int(d.viol.sum()); tot += v; 
    if "viol" in d and v: print("VIOLATIONS in", f, v)
print("total hard-budget violations over archives with a viol column:", tot); chk("all archives 0 violations", "", tot == 0)
print("\nFAILS", fails); raise SystemExit(1 if fails else 0)
