"""Protocol 21 stream builder (learner swap): real benign model updates for the OpenML domains of Protocol 15. For each task the deployed model (trained on the first 20%) is paired
with a benign refit of the same learner on a bootstrap resample of the same training window (seed fixed), predicted over the same events as the natural streams.
Output outputs/p21/benign.parquet (target, index, paired_cost, disagreement) and prints outcome facts only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/p21"
import importlib.util
spec = importlib.util.spec_from_file_location("bp", ROOT / "scripts/build_openml_p15.py"); src = open(ROOT / "scripts/build_openml_p15.py").read().replace("\nmain()", "\n")
ns = {"__name__": "bp", "__file__": str(ROOT / "scripts/build_openml_p15.py")}; exec(compile(src, "build_openml_p15", "exec"), ns)
fit, features, cost, DOM, THR = ns["fit"], ns["features"], ns["cost"], ns["DOM"], ns["THR"]
from sklearn.datasets import fetch_openml
DOM = dict(DOM); HOME = {k: "openml_p15" for k in DOM}
DOM.update({"electricity": (151, None, [("UP", "UP"), ("DOWN", "DOWN")]), "airlines": (1169, 200_000, [("DELAY", "1"), ("ONTIME", "0")]), "covertype": (150, 200_000, [("CLS1", "1"), ("CLS2", "2")])})
HOME.update({"electricity": "openml", "airlines": "openml", "covertype": "openml"})
OUT.mkdir(parents=True, exist_ok=True); rows = []; facts = {}
for dom, (oid, cap, tasks) in DOM.items():
    b = fetch_openml(data_id=oid, as_frame=True, parser="liac-arff", data_home=str(ROOT / "data/raw" / HOME[dom])); X, y = b.data, b.target.astype(str)
    if cap: X, y = X.iloc[:cap], y.iloc[:cap]
    x = features(X); n = len(y); n0 = int(0.2 * n); rng = np.random.default_rng(2026)
    for name, cls in tasks:
        pos = (y.to_numpy() == cls); i1 = np.flatnonzero(pos[:n0]); i0 = np.flatnonzero(~pos[:n0]); idx = np.concatenate([rng.choice(i1, len(i1)) if len(i1) else i1, rng.choice(i0, len(i0)) if len(i0) else i0])  # stratified bootstrap of the training window
        dep = fit(x[:n0], pos[:n0])(x[n0:])
        from sklearn.ensemble import HistGradientBoostingClassifier as G
        gb = G(max_iter=100, random_state=0).fit(x[:n0], pos[:n0]); ref = gb.predict_proba(x[n0:])[:, 1]  # benign update: learner swap (logistic -> gradient boosting), same training window
        ad, ar = (dep >= THR).astype(int), (ref >= THR).astype(int); p = pos[n0:]; z = cost(ad, p) - cost(ar, p)
        rows.append(pd.DataFrame(dict(target=f"{dom}:{name}", index=np.arange(n0, n), paired_cost=z, disagreement=ad != ar)))
        d = ad != ar; facts[f"{dom}:{name}"] = dict(events=int(n - n0), rate=round(float(d.mean()), 4), excess_per_event=round(float(z.mean()), 4), cost_on_disagreement=round(float(z[d].mean()) if d.any() else 0.0, 4))
pd.concat(rows).to_parquet(OUT / "benign.parquet", index=False); (OUT / "facts.json").write_text(json.dumps(facts, indent=1)); print(json.dumps(facts, indent=1))
