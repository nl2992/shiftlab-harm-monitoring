"""Run the registered EIA analyses on the prospective streams (docs/eia_prospective_protocol.md)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "src")]

import pandas as pd  # noqa: E402

from shiftlab.dive.eia_paired_reserve import read_streams  # noqa: E402
from shiftlab.dive.eia_validity_analysis import (  # noqa: E402
    collect_paths, injected_analysis, null_analysis, unmodified_analysis)

PATHS = (("CISO", "prospective"), ("ERCO", "prospective"))
OUT = ROOT / "outputs/eia_prospective_analysis"


def main(smoke: bool = False) -> None:
    reps = dict(null=20, rerun=40, unmodified=5, injected=5) if smoke else dict(null=1000, rerun=4000, unmodified=200, injected=200)
    streams = read_streams(ROOT / "outputs/eia_prospective")
    paths = collect_paths(streams, PATHS)
    null_df, decision = null_analysis(paths, reps["null"], reps["rerun"])
    unmod = unmodified_analysis(paths, reps["unmodified"])
    inj = injected_analysis(paths, reps["injected"])
    out = OUT.with_name(OUT.name + ("_smoke" if smoke else ""))
    out.mkdir(parents=True, exist_ok=True)
    for name, df in (("null_cells", null_df), ("unmodified", unmod), ("injected", inj)):
        df.to_csv(out / f"{name}.csv", index=False)
    (out / "decision.json").write_text(json.dumps(decision, indent=2, default=str) + "\n")
    pd.set_option("display.width", 220)
    print("null alarms total:", int(null_df.filter(like="false").sum().sum()) if len(null_df) else None)
    print(json.dumps(decision, indent=2, default=str)[:1500])
    print(unmod.head(8).round(3).to_string(index=False))
    print(inj.shape, "injected rows")


if __name__ == "__main__":
    main(smoke="--smoke" in sys.argv)
