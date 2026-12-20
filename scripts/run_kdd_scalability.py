"""C6 scalability (docs/kdd_scalability_protocol.md). Orchestrator: run_kdd_scalability.py OUT.csv ; worker: --one ARM N"""
import json, os, resource, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
ARMS = ["fixed_gate@mix", "paced_gate@mix", "paced_gate@sr", "uniform_ht@mix", "de_cusum@mix", "fixed_reserve@sr", "v2@sr", "v3@sr"]
SIZES = [10_000, 100_000, 1_000_000]


def one(arm, n):
    import numpy as np
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import DECuSumStyle, FixedGate, FixedReserve, PacedGate, UniformHT, V2TwoTimescale, V3EvidenceGrowth, run_monitor
    pol = {"fixed_gate": (FixedGate, {}), "paced_gate": (PacedGate, {}), "uniform_ht": (UniformHT, {}), "de_cusum": (DECuSumStyle, dict(h=0.05, b=0.001, on_boost=1.5)),
           "fixed_reserve": (FixedReserve, dict(reserve_frac=0.5, release_frac=0.6)), "v2": (V2TwoTimescale, dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)),
           "v3": (V3EvidenceGrowth, dict(delta=0.2, forecast="slow", kappa=2.0))}
    name, _, eng = arm.partition("@"); P, kw = pol[name]
    st = make_stream(StreamSpec("harmful_burst", family="A", n=n, harm="strong"), 74_500_000 + int(np.log10(n)))
    base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    stamps = []
    t0 = time.perf_counter(); r = run_monitor(st, P(**kw), 0.10, stop_at_alarm=False, engine=eng, stamps=stamps); wall = time.perf_counter() - t0
    gaps = np.diff(np.asarray(stamps)) * 1e6
    mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    mem_mb = mem / 1e6 if sys.platform == "darwin" else mem / 1e3
    print(json.dumps(dict(arm=arm, n=n, wall_s=wall, processed=r.stop, us_per_event=wall / max(r.stop, 1) * 1e6, peak_rss_mb=mem_mb, p50_us=float(np.percentile(gaps, 50)), p99_us=float(np.percentile(gaps, 99)),
                          max_us=float(gaps.max()), alarm=r.alarm if r.alarm is not None else -1, onset=st.onset, spent=r.spent, budget=r.budget, exhausted=int(r.exhausted), load1=os.getloadavg()[0])))


if __name__ == "__main__":
    if sys.argv[1] == "--one":
        one(sys.argv[2], int(sys.argv[3])); sys.exit()
    import pandas as pd
    rows = []
    for n in SIZES:
        for arm in ARMS:
            out = subprocess.run([sys.executable, __file__, "--one", arm, str(n)], capture_output=True, text=True)
            line = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else None
            if line is None:
                print("FAIL", arm, n, out.stderr[-300:]); continue
            rows.append(json.loads(line)); print(line, flush=True)
            pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
