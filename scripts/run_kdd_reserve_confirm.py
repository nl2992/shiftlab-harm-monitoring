"""Protocol 13 synthetic panel (docs/kdd_reserve_confirm_protocol.md). Usage: OUT.csv [workers]. Seeds 94,000,000 + 1000*cell + rep."""
import sys
sys.path.insert(0, "scripts")
import run_kdd_hpp as H
H.ARMS = {"de": H.ARMS["de"], "hpp": H.ARMS["hpp"], "hpp_accel": ("delinar", dict(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.01, mult=4.0, reserve_frac=0.5))}
H.BASE = 94_000_000; H.REPS = {"A": 100, "C": 50}
if __name__ == "__main__":
    from multiprocessing import Pool
    import pandas as pd
    first = True; n = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        for k, ch in enumerate(p.imap_unordered(H.work, list(enumerate(H.CELLS)))):
            pd.DataFrame(ch).reindex(columns=H.COLS).to_csv(sys.argv[1], mode="w" if first else "a", header=first, index=False); first = False; n += len(ch)
            print(f"cell {k+1}/{len(H.CELLS)} rows {n}", flush=True)
    print("DONE", n, flush=True)
