"""C3 null calibration (docs/kdd_calibration_protocol.md). Usage: OUT.csv"""
import sys
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import StreamSpec, make_stream  # noqa
from shiftlab.kdd.monitor import DECuSumStyle, FixedReserve, PacedGate, UniformHT, V2TwoTimescale, run_monitor  # noqa

A5 = {"v2@sr": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002), "sr"),
      "de_cusum@mix": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5), "mix"),
      "fixed_reserve@sr": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6), "sr"),
      "paced_gate@sr": (PacedGate, {}, "sr"), "uniform_ht@mix": (UniformHT, {}, "mix")}
A3 = {k: A5[k] for k in ("v2@sr", "de_cusum@mix", "paced_gate@sr")}
CONFIGS = [dict(scenario="boundary_null", r=0.05, delay=0, tariffs="unit", arms=A5), dict(scenario="boundary_null", r=0.20, delay=0, tariffs="unit", arms=A5),
           dict(scenario="boundary_burst", r=0.05, delay=0, tariffs="unit", arms=A5), dict(scenario="boundary_burst", r=0.20, delay=0, tariffs="unit", arms=A5),
           dict(scenario="boundary_burst", r=0.20, delay=25, tariffs="unit", arms=A3), dict(scenario="boundary_burst", r=0.20, delay=100, tariffs="unit", arms=A3),
           dict(scenario="boundary_burst", r=0.20, delay=0, tariffs="variable", arms=A3),
           dict(scenario="stable_null", r=0.10, delay=0, tariffs="unit", arms=A3), dict(scenario="benign_burst", r=0.10, delay=0, tariffs="unit", arms=A3)]
PATHS, CHUNK = 5000, 250


def work(a):
    ci, start = a; c = CONFIGS[ci]; rows = []
    for k in range(start, start + CHUNK):
        st = make_stream(StreamSpec(c["scenario"], family="A"), 72_100_000 + 40_000 * ci + k, c["tariffs"])
        for name, (P, kw, eng) in c["arms"].items():
            r = run_monitor(st, P(**kw), c["r"], engine=eng, delay=c["delay"])
            rows.append(dict(config=ci, scenario=c["scenario"], r=c["r"], delay=c["delay"], tariffs=c["tariffs"], arm=name, path=k,
                             alarm=int(r.alarm is not None), exhausted=int(r.exhausted), violation=int(r.spent > r.budget + 1e-9)))
    return rows


if __name__ == "__main__":
    jobs = [(ci, s) for ci in range(len(CONFIGS)) for s in range(0, PATHS, CHUNK)]
    with Pool(9) as p:
        rows = [x for ch in p.imap_unordered(work, jobs) for x in ch]
    pd.DataFrame(rows).to_csv(sys.argv[1], index=False); print(len(rows))
