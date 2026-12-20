"""Protocol 7 (docs/kdd_criteo_protocol.md): build Criteo model-pair streams. Usage: build_criteo_streams.py -> data/criteo/streams.parquet, data/criteo/facts.json"""
import json, os
import numpy as np, pandas as pd
from scipy.sparse import csr_matrix
from sklearn.linear_model import SGDClassifier
DAY = 86400; WD = float(os.environ.get("CRITEO_W_DAYS", "1")); W = int(WD * DAY); SUF = os.environ.get("CRITEO_SUFFIX", ""); NB = 1 << 20; CATS = [f"cat{i}" for i in range(1, 10)]; MAXN = 30000; MINN = 8000; NCAMP = 40; WARM = 200
d = pd.read_parquet("data/criteo/imps.parquet"); assert d.timestamp.is_monotonic_increasing
lag = (d.conversion_timestamp - d.timestamp).to_numpy(); y = ((d.attribution.to_numpy() == 1) & (d.conversion.to_numpy() == 1) & (lag >= 0) & (lag <= W)).astype(np.int8)
d["y"] = y; d["lag"] = lag
P = np.array([1000003, 1000033, 1000037, 1000039, 1000081, 1000099, 1000117, 1000121, 1000133, 1000151])
def design(df, cols, nocamp=False):
    cols = cols if nocamp else ["campaign"] + cols; X = np.stack([(df[c].to_numpy(np.int64) * P[i] + i * 7919) % NB for i, c in enumerate(cols)], 1)
    return csr_matrix((np.ones(X.size, np.float32), X.ravel(), np.arange(0, X.size + 1, X.shape[1])), shape=(len(df), NB))
def fit(mask, cols, nocamp=False):
    sub = d[mask]; m = SGDClassifier(loss="log_loss", alpha=1e-6, max_iter=5, tol=None, random_state=0).fit(design(sub, cols, nocamp), sub.y.to_numpy())
    s = m.decision_function(design(sub, cols, nocamp)); return m, float(np.quantile(s, 0.70))
t = d.timestamp.to_numpy(); allc = CATS; keep = CATS[3:]; keep2 = CATS[6:]
models = {"R": fit(t < 5 * DAY, allc), "retrain": fit(t < 10 * DAY, allc), "stale": fit(t < 2 * DAY, allc), "dropfeat": fit(t < 5 * DAY, keep), "dropmost": fit(t < 5 * DAY, keep2, nocamp=True)}
cols_of = {"R": allc, "retrain": allc, "stale": allc, "dropfeat": keep, "dropmost": keep2}
ev = d[t >= 10 * DAY]; cnt = ev.campaign.value_counts(); camps = [c for c in cnt.index if cnt[c] >= MINN][:NCAMP]
rows = []; facts = {}; ti = 0
for c in camps:
    s = ev[ev.campaign == c].iloc[:MAXN]; ts = s.timestamp.to_numpy(); bid = {k: (models[k][0].decision_function(design(s, cols_of[k], k == "dropmost")) >= models[k][1]) for k in models}; bid["random"] = ((s.uid.to_numpy() * 2654435761) % 1000003) / 1000003 >= 0.70
    v = np.where(s.attribution.to_numpy() == 1, s.cpo.to_numpy(), 0.0); u = lambda b: b * (s.y.to_numpy() * v - s.cost.to_numpy())
    fixed = np.searchsorted(ts, ts + W, side="left") - np.arange(len(s)); lg = s.lag.to_numpy(); pos = (s.y.to_numpy() == 1)
    act = np.where(pos, np.searchsorted(ts, s.conversion_timestamp.to_numpy(), side="left") - np.arange(len(s)), fixed)
    for var in ("retrain", "stale", "dropfeat", "dropmost", "random"):
        a = bid["R"] != bid[var]; cost = np.where(a, np.clip(5 * (u(bid["R"]) - u(bid[var])) / 0.1, -5, 5), 0.0)
        task = f"{c}:{var}"; facts[task] = dict(task_index=ti, n=int(len(s)), dis_rate=float(a.mean()), mean_cost_on_dis=float(cost[a].mean()) if a.any() else 0.0); ti += 1
        rows.append(pd.DataFrame(dict(target=task, index=np.arange(len(s)), disagreement=a, paired_cost=cost, ts=ts, delay_fixed=np.maximum(fixed, 1), delay_actual=np.maximum(act, 1))))
pd.concat(rows).to_parquet(f"data/criteo/streams{SUF}.parquet", index=False); json.dump(facts, open(f"data/criteo/facts{SUF}.json", "w"), indent=1)
print("tasks", len(facts), "campaigns", len(camps)); f = pd.DataFrame(facts).T; print(f.describe().round(3).to_string())
