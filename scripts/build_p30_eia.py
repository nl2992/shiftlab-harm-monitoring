"""Protocol 30 stream builder (docs/kdd_protocol30.md): all eligible EIA balancing authorities not used in Protocols 15-29.
Same construction as build_eia_forecast.py (ridge forecaster vs the EIA day-ahead forecast). Prints outcome-free facts only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "scripts")
import importlib.util
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs/p30"
src = (ROOT / "scripts/build_eia_forecast.py").read_text().replace("\nmain()", "\n")
ns = {"__file__": str(ROOT / "scripts/build_eia_forecast.py")}; exec(compile(src, "build_eia_forecast", "exec"), ns)
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
USED = {"US48", "PJM", "MIDA", "MIDW", "MISO", "TEX"}; FN, FP = 5.0, 1.0
def main():
    OUT.mkdir(parents=True, exist_ok=True); ser = ns["read"]()
    idx = pd.date_range("2022-01-01", "2026-12-14 23:00", freq="h", tz="UTC"); ts = np.asarray((idx - pd.Timestamp("1970-01-01", tz="UTC")).total_seconds(), dtype="int64")
    bas = sorted({s.split(".")[1].split("-")[0] for s in ser if s.endswith(".D.H")} & {s.split(".")[1].split("-")[0] for s in ser if s.endswith(".DF.H")})
    cand = []
    for ba in bas:
        d = ser[f"EBA.{ba}-ALL.D.H"].reindex(ts).to_numpy(); df = ser[f"EBA.{ba}-ALL.DF.H"].reindex(ts).to_numpy(); ok = np.isfinite(d) & np.isfinite(df)
        if ok.mean() >= 0.90 and np.nanmean(d) > 0: cand.append((np.nanmean(d), ba))
    cand.sort(key=lambda x: (-x[0], x[1])); tasks = [b for _, b in cand if b not in USED]
    facts, rows = {"eligible_total": len(cand), "tasks": tasks}, []
    for ti, ba in enumerate(tasks):
        d = pd.Series(ser[f"EBA.{ba}-ALL.D.H"].reindex(ts).to_numpy(), index=idx); df = pd.Series(ser[f"EBA.{ba}-ALL.DF.H"].reindex(ts).to_numpy(), index=idx)
        X = pd.DataFrame({"l24": d.shift(24), "l168": d.shift(168), "hour": idx.hour, "dow": idx.dayofweek}, index=idx); X = pd.get_dummies(X, columns=["hour", "dow"], dtype=float)
        tr = (idx < "2024-01-01") & X.notna().all(axis=1) & d.notna(); te = (idx >= "2024-01-01") & X.notna().all(axis=1) & d.notna() & df.notna()
        if tr.sum() < 1000 or te.sum() < 5000: facts[ba] = dict(skipped="too few events", train=int(tr.sum()), test=int(te.sum())); continue
        tau = float(np.nanpercentile(d[idx < "2024-01-01"], 90)); sc = StandardScaler().fit(X[tr]); m = Ridge(alpha=1.0).fit(sc.transform(X[tr]), d[tr])
        f = m.predict(sc.transform(X[te])); pos = (d[te] >= tau).to_numpy(); ad = (f >= tau).astype(int); ar = (df[te].to_numpy() >= tau).astype(int)
        c = lambda a: np.where(pos, np.where(a == 1, 0.0, FN), np.where(a == 1, FP, 0.0)); z = c(ad) - c(ar); dis = ad != ar
        fr = pd.DataFrame(dict(target=f"eia30:{ba}", index=np.arange(te.sum()), paired_cost=z, disagreement=dis)); rows.append(fr)
        n = len(z) - 200; k = int(0.10 * n); w = dis[200:200 + k]; wz = z[200:200 + k]
        facts[ba] = dict(events=int(te.sum()), disagreements=int(dis.sum()), rate=round(float(dis.mean()), 4), tau=round(tau, 1), task_index=ti,
                         win_rate=round(float(w.mean()), 4), win_excess=round(float(wz.mean()), 4))
    pd.concat(rows).to_parquet(OUT / "streams.parquet", index=False); (OUT / "facts.json").write_text(json.dumps(facts, indent=1))
    f = {k: v for k, v in facts.items() if isinstance(v, dict) and "win_rate" in v}
    print(len(cand), "eligible BAs;", len(tasks), "candidate new tasks;", len(f), "built;", sum(v["win_rate"] >= 0.02 for v in f.values()), "with window rate >= 0.02")
main()
