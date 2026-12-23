"""Protocol 23 stream builder: learner-swap benign update for Gas Sensor Array Drift tasks (same rule as Protocol 21): deployed logistic regression (batches 1-2) vs gradient boosting (same window), over batches 3-10."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import build_gas_sensor as G
from sklearn.ensemble import HistGradientBoostingClassifier
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/p21"; rows, facts = [], {}
x, y, b = G.load()
for target in range(1, 7):
    dep = G.fit(x[b <= 2], y[b <= 2], target); m = b >= 3
    gb = HistGradientBoostingClassifier(max_iter=100, random_state=0).fit(x[b <= 2], (y[b <= 2] == target).astype(int))
    ad = (dep(x[m]) >= G.THRESHOLD).astype(int); ar = (gb.predict_proba(x[m])[:, 1] >= G.THRESHOLD).astype(int); pos = (y[m] == target); z = G.cost(ad, pos) - G.cost(ar, pos)
    rows.append(pd.DataFrame(dict(target=f"gas:{target}", index=np.arange(int(m.sum())), paired_cost=z, disagreement=ad != ar)))
    d = ad != ar; facts[f"gas:{target}"] = dict(events=int(m.sum()), rate=round(float(d.mean()), 4), excess_per_event=round(float(z.mean()), 4))
pd.concat(rows).to_parquet(OUT / "benign_gas.parquet", index=False); (OUT / "facts_gas.json").write_text(json.dumps(facts, indent=1)); print(json.dumps(facts, indent=1))
