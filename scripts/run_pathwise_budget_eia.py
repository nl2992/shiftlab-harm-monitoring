"""WP6: replay Paper 3 arms on the registered EIA paired-reserve paths (descriptive).

Prerequisites, in order (none of them is run by this script):
1. The official EIA bulk archive at ``data/raw/eia/EBA.zip`` with its receipt
   (``configs/data/public/eia_bulk_multi.yaml`` documents the bounded download).
2. ``python scripts/build_eia_paired_reserve.py`` to write
   ``outputs/eia_paired_reserve/streams.parquet`` and its manifest; ``read_streams`` re-checks
   the hash here.

The real paths have no known harm onset, so the output is descriptive: per path, arm and budget,
the alarm frequency over query-coin replicates, labels, dollars and monitored fraction. WP6 is
gated on WP4 (NO-GO), so ``--descriptive`` is required.

Usage:
    python scripts/run_pathwise_budget_eia.py --frozen raea_b40_k50 --descriptive
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import time
from pathlib import Path

import pandas as pd

from shiftlab.dive import pathwise_budget as pb
from shiftlab.dive.pathwise_budget_eia import eia_arms, eia_streams

ROOT = Path(__file__).resolve().parents[1]
STREAMS_DIR = ROOT / "outputs/eia_paired_reserve"
OUT = ROOT / "outputs/pathwise_budget/eia_descriptive"
PATHS = (("CISO", "2025"), ("CISO", "2026"), ("ERCO", "2025"), ("ERCO", "2026"))
REHEARSAL = "rehearsal_2024"


def _grid():
    spec = importlib.util.spec_from_file_location(
        "pathwise_grid", ROOT / "scripts/run_pathwise_budget_grid.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", required=True)
    parser.add_argument("--descriptive", action="store_true")
    parser.add_argument("--replicates", type=int, default=200)
    parser.add_argument("--budgets", default="0.05,0.20")
    parser.add_argument(
        "--streams-dir",
        type=Path,
        default=STREAMS_DIR,
        help="paired-reserve streams built from a different archive snapshot",
    )
    args = parser.parse_args()
    streams_dir = args.streams_dir.resolve()
    grid = _grid()
    if not grid.WP4_GATE_PASSED and not args.descriptive:
        raise SystemExit("WP6 is gated on WP4, which recorded NO-GO; pass --descriptive")
    if not (streams_dir / "streams.parquet").exists():
        raise SystemExit(
            f"{streams_dir}/streams.parquet is missing: place data/raw/eia/EBA.zip, then run "
            "scripts/build_eia_paired_reserve.py"
        )
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"refusing to overwrite {OUT}")
    from shiftlab.dive.eia_paired_reserve import (
        read_streams,  # needs torch and the archive code
    )

    config = {**grid.GRID, **grid.ABLATIONS}[args.frozen]
    by_key = {(s.respondent, s.window): s for s in read_streams(streams_dir)}
    arms = eia_arms(args.frozen, config)
    budgets = [float(b) for b in args.budgets.split(",")]
    started = time.perf_counter()
    rows = []
    for k, (respondent, window) in enumerate(PATHS):
        streams = eia_streams(
            by_key[(respondent, window)],
            by_key[(respondent, REHEARSAL)],
            path_index=k,
            replicates=args.replicates,
        )
        for budget in budgets:
            for arm in arms:
                result = pb.replay(streams, arm, budget, alt_mean=pb.ALT_MEAN)
                alarmed = result.first_alarm >= 0
                rows.append(
                    {
                        "respondent": respondent,
                        "window": window,
                        "events": streams.disagreement.shape[1],
                        "disagreement_rate": float(streams.disagreement[0].mean()),
                        "budget_rate": budget,
                        "arm": arm.name,
                        "kind": arm.kind,
                        "engine": arm.engine,
                        "replicates": streams.n,
                        "alarm_frequency": float(alarmed.mean()),
                        "median_first_alarm": float(pd.Series(result.first_alarm[alarmed]).median())
                        if alarmed.any()
                        else None,
                        "labels": float(result.labels.mean()),
                        "dollars": float(result.dollars.mean()),
                        "budget": float(result.budget.mean()),
                        "monitored_fraction": float(
                            (result.exhausted_at / streams.disagreement.shape[1]).mean()
                        ),
                    }
                )
    OUT.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "summary.csv", index=False)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    manifest = {
        "frozen": args.frozen,
        "descriptive": bool(args.descriptive),
        "wp4_gate_passed": grid.WP4_GATE_PASSED,
        "replicates": args.replicates,
        "budgets": budgets,
        "paths": [list(p) for p in PATHS],
        "streams_dir": str(streams_dir.relative_to(ROOT)),
        "streams_manifest": json.loads(
            (streams_dir / "manifest.json").read_text(encoding="utf-8")
        ),
        "git_head": head,
        "wall_seconds": time.perf_counter() - started,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    with pd.option_context("display.width", 200, "display.max_rows", 400):
        print(frame.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
