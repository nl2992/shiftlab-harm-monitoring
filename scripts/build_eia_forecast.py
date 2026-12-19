"""Build C4b paired streams from the prospective EBA archive (docs/kdd_c4b_protocol.md). Outcome-free facts only."""
import json, re, zipfile
from datetime import datetime, UTC
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
ROOT = Path(__file__).resolve().parents[1]; ARCH = ROOT / "data/raw/eia_prospective/EBA_prospective.zip"; OUT = ROOT / "outputs/eia_forecast"
FN, FP = 5.0, 1.0
def read():
    import pickle, os
    cache = os.environ.get('EBA_CACHE')
    if cache and os.path.exists(cache): return pickle.load(open(cache, 'rb'))
    ser = {}
    with zipfile.ZipFile(ARCH) as z:
        name = [n for n in z.namelist() if Path(n).name == "EBA.txt"][0]
        with z.open(name) as f:
            for line in f:
                if b".H" not in line[:200] or (b"-ALL.D.H" not in line[:200] and b"-ALL.DF.H" not in line[:200]): continue
                it = json.loads(line); sid = it["series_id"]
                if not re.fullmatch(r"EBA\.[A-Z0-9]+-ALL\.(D|DF)\.H", sid): continue
                ser[sid] = pd.Series({int(datetime.strptime(p, "%Y%m%dT%H").replace(tzinfo=UTC).timestamp()): (np.nan if v is None else float(v)) for p, v in it["data"]})
    return ser
def main():
    OUT.mkdir(parents=True, exist_ok=True); ser = read()
    idx = pd.date_range("2022-01-01", "2026-12-14 23:00", freq="h", tz="UTC"); ts = np.asarray((idx - pd.Timestamp("1970-01-01", tz="UTC")).total_seconds(), dtype="int64")
    bas = sorted({s.split(".")[1].split("-")[0] for s in ser if s.endswith(".D.H")} & {s.split(".")[1].split("-")[0] for s in ser if s.endswith(".DF.H")})
    cand = []
    for ba in bas:
        d = ser[f"EBA.{ba}-ALL.D.H"].reindex(ts).to_numpy(); df = ser[f"EBA.{ba}-ALL.DF.H"].reindex(ts).to_numpy()
        ok = np.isfinite(d) & np.isfinite(df)
        if ok.mean() >= 0.90 and np.nanmean(d) > 0: cand.append((np.nanmean(d), ba))
    cand.sort(key=lambda x: (-x[0], x[1])); tasks = [b for _, b in cand[:6]]
    facts, rows = {"eligible": len(cand), "tasks": tasks}, []
    for ti, ba in enumerate(tasks):
        d = pd.Series(ser[f"EBA.{ba}-ALL.D.H"].reindex(ts).to_numpy(), index=idx); df = pd.Series(ser[f"EBA.{ba}-ALL.DF.H"].reindex(ts).to_numpy(), index=idx)
        X = pd.DataFrame({"l24": d.shift(24), "l168": d.shift(168), "hour": idx.hour, "dow": idx.dayofweek}, index=idx)
        X = pd.get_dummies(X, columns=["hour", "dow"], dtype=float)
        tr = (idx < "2024-01-01") & X.notna().all(axis=1) & d.notna(); te = (idx >= "2024-01-01") & X.notna().all(axis=1) & d.notna() & df.notna()
        tau = float(np.nanpercentile(d[idx < "2024-01-01"], 90)); sc = StandardScaler().fit(X[tr]); m = Ridge(alpha=1.0).fit(sc.transform(X[tr]), d[tr])
        f = m.predict(sc.transform(X[te])); pos = (d[te] >= tau).to_numpy(); ad = (f >= tau).astype(int); ar = (df[te].to_numpy() >= tau).astype(int)
        c = lambda a: np.where(pos, np.where(a == 1, 0.0, FN), np.where(a == 1, FP, 0.0))
        fr = pd.DataFrame(dict(target=f"eia:{ba}", index=np.arange(te.sum()), paired_cost=c(ad) - c(ar), disagreement=ad != ar)); rows.append(fr)
        facts[ba] = dict(events=int(te.sum()), disagreements=int((ad != ar).sum()), rate=round(float((ad != ar).mean()), 4), tau=round(tau, 1), task_index=ti)
    pd.concat(rows).to_parquet(OUT / "streams.parquet", index=False); (OUT / "facts.json").write_text(json.dumps(facts, indent=2)); print(json.dumps(facts, indent=1))
main()
