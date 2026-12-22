"""Protocol 15 (docs/kdd_realworld_protocol.md): extended OpenML streams, same construction as build_openml_streams.py. Prints outcome-free facts only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/openml_p15"; THR, FN, FP = 1 / 6, 5.0, 1.0
DOM = {"bank": (1461, None, [("YES", "2"), ("NO", "1")]), "creditcard": (1597, 200_000, [("FRAUD", "1"), ("LEGIT", "0")]),
       "kdd99": (1113, 200_000, [("NORMAL", "normal"), ("SMURF", "smurf"), ("NEPTUNE", "neptune")]), "eeg": (1471, None, [("C1", "1"), ("C2", "2")])}
def features(df):
    X = df.drop(columns=[df.attrs["target"]]) if False else df
    num = X.select_dtypes("number"); cat = X.select_dtypes(exclude="number")
    parts = [num]
    for c in cat.columns:
        if cat[c].nunique() <= 10: parts.append(pd.get_dummies(cat[c], prefix=c, dtype=float))
    return pd.concat(parts, axis=1).to_numpy(float)
def fit(x, y):
    sc = StandardScaler().fit(x); m = LogisticRegression(C=1.0, max_iter=500).fit(sc.transform(x), y)
    return lambda z: m.predict_proba(sc.transform(z))[:, 1]
def cost(a, pos): return np.where(pos, np.where(a == 1, 0.0, FN), np.where(a == 1, FP, 0.0))
def main():
    OUT.mkdir(parents=True, exist_ok=True); facts, rows = {}, []; ti = 0
    for dom, (oid, cap, tasks) in DOM.items():
        b = fetch_openml(data_id=oid, as_frame=True, parser="liac-arff", data_home=str(ROOT / "data/raw/openml_p15"))
        X, y = b.data, b.target.astype(str)
        if cap: X, y = X.iloc[:cap], y.iloc[:cap]
        x = features(X); n = len(y); n0 = int(0.2 * n); edges = np.linspace(n0, n, 9).astype(int)
        for name, cls in tasks:
            pos = (y.to_numpy() == cls); dep = fit(x[:n0], pos[:n0])(x[n0:]); ref = np.zeros(n - n0)
            for k in range(8):
                lo, hi = edges[k], edges[k + 1]; tr = slice(max(0, lo - 50_000), lo)
                ref[lo - n0:hi - n0] = fit(x[tr], pos[tr])(x[lo:hi])
            ad, ar = (dep >= THR).astype(int), (ref >= THR).astype(int); p = pos[n0:]; z = cost(ad, p) - cost(ar, p)
            fr = pd.DataFrame(dict(target=f"{dom}:{name}", index=np.arange(n0, n), paired_cost=z, disagreement=ad != ar)); rows.append(fr)
            facts[f"{dom}:{name}"] = dict(events=int(n - n0), disagreements=int((ad != ar).sum()), rate=round(float((ad != ar).mean()), 4), task_index=ti); ti += 1
    pd.concat(rows).to_parquet(OUT / "streams.parquet", index=False); (OUT / "facts.json").write_text(json.dumps(facts, indent=2)); print(json.dumps(facts, indent=1))
main()
