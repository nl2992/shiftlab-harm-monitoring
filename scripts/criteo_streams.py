"""Protocol 7 stream loader (docs/kdd_criteo_protocol.md)."""
import os
from pathlib import Path
import numpy as np, pandas as pd
from shiftlab.kdd.burst import Stream, StreamSpec
ROOT = Path(__file__).resolve().parents[1]; SUF = os.environ.get("CRITEO_SUFFIX", ""); WARM = 200; RHO_BURST = 0.41
_f = None
def frame():
    global _f
    if _f is None: _f = pd.read_parquet(ROOT / f"data/criteo/streams{SUF}.parquet")
    return _f
def tasks():
    import json
    facts = json.load(open(ROOT / f"data/criteo/facts{SUF}.json")); return [(k, v["task_index"]) for k, v in facts.items()]
def make(task, seed, null, timing="fixed", prefix=False):
    f = frame(); f = f[f.target == task].sort_values("index"); a = f.disagreement.to_numpy(bool); z = f.paired_cost.to_numpy(float)
    dl = f["delay_fixed" if timing == "fixed" else "delay_actual"].to_numpy(np.int64)
    if null: z = z * np.where(np.random.default_rng([seed, 1]).random(len(z)) < 0.5, -1.0, 1.0)
    a, z, dl, va = a[WARM:], z[WARM:], dl[WARM:], a[:WARM]; n = len(z); Lb = 0
    if prefix:
        Lb = int(min(n, np.ceil(0.10 * n / RHO_BURST))); rng = np.random.default_rng([seed, 7]); a = np.concatenate([rng.random(Lb) < RHO_BURST, a]); z = np.concatenate([np.zeros(Lb), z])
        dl = np.concatenate([np.ones(Lb, np.int64), dl]); n = Lb + n
    spec = StreamSpec("stable_null", family="A", n=n, n_val=WARM)
    return Stream(spec, a, z, np.ones(n), np.random.default_rng(seed).random(n), va, np.ones(WARM), np.zeros(n), np.zeros(n), None), dl, Lb
