"""Apply the frozen selection rule of docs/kdd_accel_protocol.md to the dev archives. Protocol 9 selection. Usage: SYNTH.csv REAL.csv."""
import sys
import numpy as np, pandas as pd
S = pd.read_csv(sys.argv[1]); R = pd.read_csv(sys.argv[2]); R["task"] = R.task.astype(str)
if "--all-tasks" not in sys.argv:  # protocol 6 amendment 1: informative tasks only (full-feedback alarm at delay 0, as in protocol 5)
    rd = pd.read_csv("artifacts/kdd_raw/realdelay.csv.gz"); ff = rd[(rd.arm == "full_feedback@sr") & (rd.delay == 0) & (rd["null"] == 0) & (rd.alarm >= 0)]
    inf = set(zip(ff.ds, ff.task.astype(str))); R = R[[(a, b) in inf for a, b in zip(R.ds, R.task)]]; print("informative tasks", len(inf), "rows", len(R))
hpp = "hpp"; arms = [a for a in S.arm.unique() if a.startswith("res_")]
def syn(arm):
    d = S[S.arm == arm]
    return dict(viol=int(d.viol.sum()), pre=int(d.pre_alarm.sum()), bb_exh=d[d.scenario == "benign_burst"].exhausted.mean(), late=d[d.scenario == "repeated_benign_then_harm"].detected.mean(),
                single=d[d.scenario == "benign_then_harm"].detected.mean(), bth=d[d.scenario == "benign_then_harm"].detected.mean(), hbs=d[d.scenario == "harmful_burst"].detected.mean(), hb=d[d.scenario == "harmful_burst"].detected.mean())
def real(arm):
    d = R[R.arm == arm]; a = d[d["null"] == 0]; n = d[d["null"] == 1]
    return dict(viol=int(d.viol.sum()), pre=int(a.pre_alarm.sum() + n.alarm.ge(0).sum()), nat=a.nat_alarm.mean(), rem=a.rem_at_prefix_end.mean())
base_s, base_r = syn(hpp), real(hpp); rows = []
for a in [hpp, "de_cusum", "acc_w300_t0.003_m4"] + arms:
    s, r = syn(a), real(a); rows.append(dict(arm=a, **{f"s_{k}": v for k, v in s.items()}, **{f"r_{k}": v for k, v in r.items()}))
T = pd.DataFrame(rows).round(3); print(T.to_string(index=False))
el = []
for a in arms:
    s, r = syn(a), real(a)
    ok = s["viol"] == 0 and r["viol"] == 0 and s["pre"] == 0 and r["pre"] == 0 and s["bb_exh"] <= base_s["bb_exh"] + 0.03 and s["late"] >= base_s["late"] - 0.01 and s["bth"] >= base_s["bth"] - 0.02 and r["rem"] >= base_r["rem"] - 0.05
    if ok: el.append((a, r["nat"]))
print("\neligible:", len(el))
if el:
    best = max(e[1] for e in el); tied = [a for a, v in el if best - v <= 0.005]
    key = lambda a: (float(a.split("_m")[1]), -float(a.split("_t")[1].split("_")[0]))
    pick = min(tied, key=key); print("pick:", pick, "real nat", round(dict(el)[pick], 3), "vs hpp", round(base_r["nat"], 3), "-> adopt" if (dict(el)[pick] >= base_r["nat"] + 0.01 and syn(pick)["hbs"] >= base_s["hbs"] + 0.01) else "-> hpp stays (real gain or single-episode gain < 0.01)")
