"""Build paired decision streams from UNSW-NB15 (docs/unsw_protocol.md). Prints outcome-free facts (event and disagreement counts) only.

Order: all 2,540,047 flows sorted by Stime (stable). Deployed: logistic regression fit once on the first 200,000 flows.
Reference: refit at the start of each 100,000-flow block b >= 3 on the most recent 200,000 flows before the block (labels assumed available at block start).
Stream: every 100th flow from position 200,000 on. Tasks: any attack, and attack_cat in {Generic, Exploits, Fuzzers, DoS}.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/raw/unsw_nb15/extracted"
OUT = ROOT / "outputs/unsw"
THRESHOLD, FN, FP = 1 / 6, 5.0, 1.0
TASKS = ["any", "Generic", "Exploits", "Fuzzers", "DoS"]
NUM = ["dur", "sbytes", "dbytes", "sttl", "dttl", "sloss", "dloss", "Sload", "Dload", "Spkts", "Dpkts", "swin", "dwin", "smeansz", "dmeansz",
       "trans_depth", "res_bdy_len", "Sjit", "Djit", "Sintpkt", "Dintpkt", "tcprtt", "synack", "ackdat", "ct_state_ttl", "ct_flw_http_mthd",
       "ct_ftp_cmd", "ct_srv_src", "ct_srv_dst", "ct_dst_ltm", "ct_src_ltm", "ct_src_dport_ltm", "ct_dst_sport_ltm", "ct_dst_src_ltm"]
TRAIN0, BLOCK, WINDOW, THIN = 200_000, 100_000, 200_000, 100


def load():
    cols = [l.split(",")[1].strip() for l in (DIR / "NUSW-NB15_features.csv").read_text(encoding="latin-1").splitlines()[1:50]]
    cols = [c.replace(" ", "") for c in cols]
    frames = [pd.read_csv(DIR / f"UNSW-NB15_{k}.csv", header=None, names=cols, encoding="latin-1", low_memory=False) for k in range(1, 5)]
    d = pd.concat(frames, ignore_index=True)
    d["Stime"] = d["Stime"].astype(float)
    d = d.sort_values("Stime", kind="stable").reset_index(drop=True)
    d["attack_cat"] = d["attack_cat"].fillna("").astype(str).str.strip()
    d.loc[d.attack_cat == "Backdoors", "attack_cat"] = "Backdoor"
    return d


def features(d):
    num = d[NUM].apply(pd.to_numeric, errors="coerce").fillna(0.0).to_numpy(float)
    num = np.sign(num) * np.log1p(np.abs(num))
    cats = []
    for c, keep in (("proto", 8), ("state", 8), ("service", 8)):
        top = d[c].astype(str).value_counts().index[:keep]
        cats.append(np.stack([(d[c].astype(str) == t).to_numpy(float) for t in top], 1))
    return np.hstack([num] + cats)


def fit(x, y):
    sc = StandardScaler().fit(x)
    m = LogisticRegression(C=1.0, max_iter=500).fit(sc.transform(x), y)
    return lambda z: m.predict_proba(sc.transform(z))[:, 1]


def main():
    d = load(); x = features(d); n = len(d)
    assert n == 2_540_047, n  # the project page says 2,540,044; the files hold 3 more rows
    cat, lab = d.attack_cat.to_numpy(), d.Label.astype(int).to_numpy()
    pos_all = {t: (lab == 1) if t == "any" else (cat == t) for t in TASKS}
    pos_idx = np.arange(TRAIN0, n, THIN)
    facts = dict(n_flows=n, stream_events=int(len(pos_idx)), stime_first=float(d.Stime.iloc[0]), stime_last=float(d.Stime.iloc[-1]), tasks={})
    rows = []
    for t in TASKS:
        y = pos_all[t].astype(int)
        deployed = fit(x[:TRAIN0], y[:TRAIN0])
        pdep, pref = np.zeros(len(pos_idx)), np.zeros(len(pos_idx))
        for b in range(TRAIN0 // BLOCK, n // BLOCK + 1):
            lo, hi = b * BLOCK, min((b + 1) * BLOCK, n)
            sel = (pos_idx >= lo) & (pos_idx < hi)
            if not sel.any():
                continue
            xs = x[pos_idx[sel]]
            pdep[sel] = deployed(xs)
            tr = slice(max(0, lo - WINDOW), lo)
            pref[sel] = fit(x[tr], y[tr])(xs) if y[tr].min() != y[tr].max() else float(y[tr][0])
        a_dep, a_ref = (pdep >= THRESHOLD).astype(int), (pref >= THRESHOLD).astype(int)
        pos = pos_all[t][pos_idx]
        c = lambda a: np.where(pos, np.where(a == 1, 0.0, FN), np.where(a == 1, FP, 0.0))
        z = c(a_dep) - c(a_ref)
        rows.append(pd.DataFrame(dict(target=t, index=pos_idx, block=pos_idx // BLOCK, stime=d.Stime.to_numpy()[pos_idx], positive=pos,
                                      deployed_p=pdep, reference_p=pref, deployed_action=a_dep, reference_action=a_ref, paired_cost=z,
                                      disagreement=a_dep != a_ref)))
        dis = a_dep != a_ref
        facts["tasks"][t] = dict(disagreements=int(dis.sum()), rate=round(float(dis.mean()), 4),
                                 per_quarter=[int(v.sum()) for v in np.array_split(dis, 4)])
    OUT.mkdir(parents=True, exist_ok=True)
    pd.concat(rows).to_parquet(OUT / "streams.parquet", index=False)
    (OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n")
    print(json.dumps(facts, indent=1))


if __name__ == "__main__":
    main()
