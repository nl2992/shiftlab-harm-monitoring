"""Build paired decision streams from Gas Sensor Array Drift (docs/gas_sensor_protocol.md).

Task g in 1..6: act (alarm) if P(gas == g) >= 1/6 (FN 5, FP 1). Deployed: logistic regression fit once on batches 1-2.
Reference: refit at the start of each batch b >= 3 on all labelled rows of batches < b.
Prints outcome-free facts only (event counts, disagreement counts).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/raw/gas_sensor_drift/extracted/Dataset"
OUT = ROOT / "outputs/gas_sensor"
THRESHOLD, FN, FP = 1 / 6, 5.0, 1.0


def load():
    xs, ys, bs = [], [], []
    for b in range(1, 11):
        for line in (DATA / f"batch{b}.dat").read_text().splitlines():
            head, *feats = line.split()
            xs.append([float(f.split(":")[1]) for f in feats]); ys.append(int(head.split(";")[0])); bs.append(b)
    return np.asarray(xs), np.asarray(ys), np.asarray(bs)


def fit(x, y, target):
    scaler = StandardScaler().fit(x)
    model = LogisticRegression(C=1.0, max_iter=2000).fit(scaler.transform(x), (y == target).astype(int))
    return lambda z: model.predict_proba(scaler.transform(z))[:, 1]


def cost(action, positive):
    return np.where(positive, np.where(action == 1, 0.0, FN), np.where(action == 1, FP, 0.0))


def main() -> None:
    x, y, b = load()
    assert x.shape == (13910, 128), x.shape
    facts, rows = {}, []
    for target in range(1, 7):
        deployed = fit(x[b <= 2], y[b <= 2], target)
        pd_ = np.zeros(len(y)); pr_ = np.zeros(len(y))
        for batch in range(3, 11):
            m = b == batch
            pd_[m] = deployed(x[m])
            pr_[m] = fit(x[b < batch], y[b < batch], target)(x[m])
        stream = b >= 3
        a_dep, a_ref = (pd_ >= THRESHOLD).astype(int), (pr_ >= THRESHOLD).astype(int)
        pos = y == target
        z = cost(a_dep, pos) - cost(a_ref, pos)
        frame = pd.DataFrame(dict(target=target, batch=b, index=np.arange(len(y)), positive=pos, deployed_p=pd_, reference_p=pr_,
                                  deployed_action=a_dep, reference_action=a_ref, paired_cost=z, disagreement=a_dep != a_ref))[stream]
        rows.append(frame)
        d = frame.disagreement.to_numpy()
        facts[target] = dict(events=int(stream.sum()), disagreements=int(d.sum()), disagreement_rate=round(float(d.mean()), 4),
                             per_batch=[int(d[frame.batch.to_numpy() == k].sum()) for k in range(3, 11)])
    OUT.mkdir(parents=True, exist_ok=True)
    pd.concat(rows).to_parquet(OUT / "streams.parquet", index=False)
    (OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n")
    print(json.dumps(facts, indent=1))


if __name__ == "__main__":
    main()
