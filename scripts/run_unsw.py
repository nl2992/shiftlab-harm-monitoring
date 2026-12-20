"""UNSW-NB15 monitors; protocol docs/unsw_protocol.md (frozen first). --smoke | --alt | --null"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from shiftlab.dive.gated_monitor_comparison import replay_gated  # noqa: E402

OUT = ROOT / "outputs/unsw"
WARM = 200
BUDGETS = (0.05, 0.10, 0.20)
TASKS = ["any", "Generic", "Exploits", "Fuzzers", "DoS"]
_cache: dict = {}


def stream(target):
    if "frame" not in _cache:
        _cache["frame"] = pd.read_parquet(OUT / "streams.parquet")
    f = _cache["frame"]
    f = f[f.target == target].sort_values("index")
    return f.block.to_numpy(), f.disagreement.to_numpy(bool), f.paired_cost.to_numpy(float)


def one(task):
    target, budget, arm, seed, null = task
    batch, active, z = stream(target)
    n = len(z)
    if null:
        z = z * np.where(np.random.default_rng([seed, 1]).random(n) < 0.5, -1.0, 1.0)
    coins = np.random.default_rng([seed, 0]).random(n - WARM)
    ones = np.ones(n - WARM)
    queryable = active if arm == "gated" else np.ones(n, bool)
    res = replay_gated(arm="gated_ht_paced" if arm == "gated" else "gated_ht_fixed", x=np.zeros((n - WARM, 1)),
                       paired_cost=z[WARM:], disagreement=queryable[WARM:], tariffs=ones, uniforms=coins,
                       validation_disagreement=queryable[:WARM], validation_tariffs=np.ones(WARM), budget_rate=budget)
    alarm = res.first_alarm
    return dict(target=target, budget=budget, arm=arm, seed=seed, alarm=-1 if alarm is None else int(alarm),
                alarm_block=-1 if alarm is None else int(batch[WARM + alarm]), labels=int(res.queried.sum()),
                processed=len(res.increments))


def cp_upper(k, n):
    return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))


def pool_run(tasks):
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        return pd.DataFrame(pool.map(one, tasks, chunksize=8))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--smoke"
    if mode == "--smoke":
        tasks = [(t, 0.10, a, 70200000 + s, False) for t in ("Generic", "DoS") for a in ("gated", "uniform") for s in range(4)]
        print(pool_run(tasks).groupby(["target", "arm"]).agg(alarm=("alarm", "median"), labels=("labels", "mean")))
    if mode == "--alt":
        tasks = [(t, b, a, 70000000 + s, False) for t in TASKS for b in BUDGETS for a in ("gated", "uniform") for s in range(100)]
        tasks += [(t, 1.0, "uniform", 70000000, False) for t in TASKS]  # full feedback
        d = pool_run(tasks); d.to_parquet(OUT / "alt_streams.parquet", index=False)
        g = d.assign(alarmed=d.alarm >= 0).groupby(["target", "budget", "arm"]).agg(
            n=("seed", "size"), alarm_prob=("alarmed", "mean"), median_alarm=("alarm", lambda s: float(np.median(s[s >= 0])) if (s >= 0).any() else np.nan),
            median_batch=("alarm_block", lambda s: float(np.median(s[s >= 0])) if (s >= 0).any() else np.nan), labels=("labels", "mean"),
            processed=("processed", "mean")).reset_index()
        g.to_csv(OUT / "alt_summary.csv", index=False); print(g.round(3).to_string(index=False))
    if mode == "--null":
        tasks = [(t, b, a, 70100000 + s, True) for t in TASKS for b in (0.05, 0.20) for a in ("gated", "uniform") for s in range(400)]
        d = pool_run(tasks); d.to_parquet(OUT / "null_streams.parquet", index=False)
        rows = []
        for (t, b, a), c in d.groupby(["target", "budget", "arm"]):
            k = int((c.alarm >= 0).sum()); rows.append(dict(target=t, budget=b, arm=a, n=len(c), false_alarms=k, rate=k / len(c), cp_upper95=cp_upper(k, len(c))))
        t = pd.DataFrame(rows); t.to_csv(OUT / "null_summary.csv", index=False); print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
