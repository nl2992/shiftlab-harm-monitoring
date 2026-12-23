"""Protocol 27 stream builder: three benign update types for the OpenML and Gas Sensor tasks (outcome-free facts printed).
U1 learner swap (logistic -> gradient boosting, same window); U2 refit on a doubled training window (first 40% of the stream for OpenML; batches 1-4 for gas); U3 decision-threshold change 1/6 -> 1/4 of the deployed model.
Output outputs/p27/pool_<type>.parquet (target, index, paired_cost, disagreement) and facts.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/p27"; OUT.mkdir(parents=True, exist_ok=True)
src = open(ROOT / "scripts/build_openml_p15.py").read().replace("\nmain()", "\n"); ns = {"__name__": "bp", "__file__": "x"}; exec(compile(src, "bp", "exec"), ns)
fit, features, cost, DOM, THR = ns["fit"], ns["features"], ns["cost"], dict(ns["DOM"]), ns["THR"]
from sklearn.datasets import fetch_openml
from sklearn.ensemble import HistGradientBoostingClassifier as G
DOM.update({"electricity": (151, None, [("UP", "UP")]), "covertype": (150, 200_000, [("CLS2", "2")])}); DOM = {k: v for k, v in DOM.items() if k in ("bank", "eeg", "electricity", "covertype")}
DOM["bank"] = (1461, None, [("YES", "2")]); DOM["eeg"] = (1471, None, [("C1", "1")])
HOME = {"bank": "openml_p15", "eeg": "openml_p15", "electricity": "openml", "covertype": "openml"}
pools = {u: [] for u in ("U1", "U2", "U3")}; facts = {}
def add(name, u, ad, ar, pos):
    z = cost(ad, pos) - cost(ar, pos); d = ad != ar
    pools[u].append(pd.DataFrame(dict(target=name, index=np.arange(len(z)), paired_cost=z, disagreement=d))); facts[f"{name}|{u}"] = dict(events=int(len(z)), rate=round(float(d.mean()), 4), excess_per_event=round(float(z.mean()), 4))
for dom, (oid, cap, tasks) in DOM.items():
    b = fetch_openml(data_id=oid, as_frame=True, parser="liac-arff", data_home=str(ROOT / "data/raw" / HOME[dom])); X, y = b.data, b.target.astype(str)
    if cap: X, y = X.iloc[:cap], y.iloc[:cap]
    x = features(X); n = len(y); n0 = int(0.2 * n); n1 = int(0.4 * n)
    for tn, cls in tasks:
        pos = (y.to_numpy() == cls); name = f"{dom}:{tn}"; dep = fit(x[:n0], pos[:n0])(x[n1:]); p = pos[n1:]; ad = (dep >= THR).astype(int)
        gb = G(max_iter=100, random_state=0).fit(x[:n0], pos[:n0]); add(name, "U1", ad, (gb.predict_proba(x[n1:])[:, 1] >= THR).astype(int), p)
        add(name, "U2", ad, (fit(x[:n1], pos[:n1])(x[n1:]) >= THR).astype(int), p)
        add(name, "U3", ad, (dep >= 0.25).astype(int), p)
import build_gas_sensor as GS
xg, yg, bg = GS.load()
for target in (1, 2, 4, 5):
    dep = GS.fit(xg[bg <= 2], yg[bg <= 2], target); m = bg >= 5; pos = (yg[m] == target); ad_p = dep(xg[m]); ad = (ad_p >= GS.THRESHOLD).astype(int); name = f"gas:{target}"
    gb = G(max_iter=100, random_state=0).fit(xg[bg <= 2], (yg[bg <= 2] == target).astype(int)); add(name, "U1", ad, (gb.predict_proba(xg[m])[:, 1] >= GS.THRESHOLD).astype(int), pos)
    add(name, "U2", ad, (GS.fit(xg[bg <= 4], yg[bg <= 4], target)(xg[m]) >= GS.THRESHOLD).astype(int), pos)
    add(name, "U3", ad, (ad_p >= 0.25).astype(int), pos)
for u, fr in pools.items(): pd.concat(fr).to_parquet(OUT / f"pool_{u}.parquet", index=False)
(OUT / "facts.json").write_text(json.dumps(facts, indent=1))
for k, v in facts.items(): print(k, v)
