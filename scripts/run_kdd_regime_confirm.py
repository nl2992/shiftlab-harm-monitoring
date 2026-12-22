"""Protocol 14 (docs/kdd_regime_confirm_protocol.md). Usage: OUT.csv [workers]. Seeds 98,500,000 + 1000*cell + rep, 300 reps."""
import itertools, sys
sys.path.insert(0, "scripts")
import run_kdd_regime as R
def cells():
    c = []
    for b, dm, du, d in itertools.product((0.05, 0.10, 0.20), (2,), (1200,), (25, 100)): c.append(dict(regime="R1", budget=b, demand=dm, duration=du, delay=d))
    for b, dm, du, d in itertools.product((0.10, 0.20), (0, 0.25), (240,), (25, 100)): c.append(dict(regime="R2", budget=b, demand=dm, duration=du, delay=d))
    for b, dm, du, d in itertools.product((0.10, 0.20), (0, 0.25), (1200,), (25, 100)): c.append(dict(regime="R3", budget=b, demand=dm, duration=du, delay=d))
    for b, dm, du, d in itertools.product((0.05, 0.10, 0.20), (0.25,), (600,), (25, 100)): c.append(dict(regime="R4", budget=b, demand=dm, duration=du, delay=d))
    for b, dm, du, d in itertools.product((0.025,), (0, 1), (1200,), (25, 100)): c.append(dict(regime="R5", budget=b, demand=dm, duration=du, delay=d))
    return c
R.CELLS = cells(); R.BASE = 98_500_000; R.REPS = 300
if __name__ == "__main__":
    from multiprocessing import Pool
    import pandas as pd
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as p:
        for k, ch in enumerate(p.imap_unordered(R.work, list(enumerate(R.CELLS)))):
            pd.DataFrame(ch).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(R.CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
