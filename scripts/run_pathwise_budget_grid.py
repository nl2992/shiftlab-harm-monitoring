"""Run Paper 3 arms on a registered seed block; write per-stream metrics.

Usage: python scripts/run_pathwise_budget_grid.py --block dev --stage wp1
Blocks and seeds are fixed in docs/pathwise_harm_budget/charter.md, Section 9.
"""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from shiftlab.dive import pathwise_budget as pb

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {
    "smoke": ("G1", range(65_000_000, 65_000_020)),
    "dev": ("G1", range(65_100_000, 65_100_100)),
    "g2dev": ("G2", range(65_150_000, 65_150_100)),
    "null": ("G1", range(65_200_000, 65_202_000)),
    "null_rerun": ("G1", range(65_250_000, 65_252_000)),
    "confirm": ("G1", range(65_300_000, 65_300_300)),
    "g2confirm": ("G2", range(65_400_000, 65_400_300)),
}
GRID = {
    f"raea_b{int(beta * 100)}_k{int(kappa * 100)}": pb.RAEAConfig(
        reserve=beta, kappa=kappa
    )
    for beta in (0.2, 0.3, 0.4)
    for kappa in (0.25, 0.5)
}
ABLATIONS = {
    "raea_timeonly": pb.RAEAConfig(kappa=None),
    "raea_noreserve": pb.RAEAConfig(reserve=0.0),
    "raea_reserveonly": pb.RAEAConfig(growth=False),
}


def arms_for(stage: str, frozen: str | None) -> list[pb.Arm]:
    incumbents = [a for a in pb.standard_arms({}) if a.kind != "raea"]
    if stage == "wp1":
        return incumbents
    if stage in {"wp4", "misaligned"}:
        return pb.standard_arms({**GRID, **ABLATIONS})
    if stage in {"null", "confirm"}:
        if frozen is None:
            raise ValueError(
                "--frozen is required: the RAEA configuration fixed after WP4"
            )
        config = {**GRID, **ABLATIONS}[frozen]
        return pb.standard_arms(
            {frozen: config, **{k: v for k, v in ABLATIONS.items()}}
        )
    raise ValueError(stage)


def scenarios_for(stage: str, generator: str) -> list[str]:
    if stage == "null":
        return list(pb.NULL_SCENARIOS) if generator == "G1" else ["N2_benign_burst"]
    if stage == "misaligned":
        return list(pb.MISALIGNED_SCENARIOS) if generator == "G1" else ["S3_wide"]
    if generator == "G2":
        return [s for s in pb.G2_SCENARIOS if not s.startswith("N") and s != "S3_wide"]
    return list(pb.G1_SCENARIOS)


def _job(args):
    generator, scenario, seeds, budget, arm = args
    if generator == "G1":
        spec = {**pb.G1_SCENARIOS, **pb.MISALIGNED_SCENARIOS, **pb.NULL_SCENARIOS}[
            scenario
        ]
        streams = pb.generate_g1(spec, seeds, pb.HARM_MEAN)
    else:
        streams = pb.generate_g2(scenario, seeds, pb.HARM_MEAN)
    start = time.perf_counter()
    result = pb.replay(streams, arm, budget, alt_mean=pb.ALT_MEAN)
    metrics = pb.stream_metrics(streams, result)
    frame = pd.DataFrame(metrics)
    frame.insert(0, "seed", streams.seeds)
    frame.insert(1, "first_alarm", result.first_alarm)
    frame.insert(1, "onset", streams.onset)
    frame.insert(0, "engine", arm.engine)
    frame.insert(0, "kind", arm.kind)
    frame.insert(0, "arm", arm.name)
    frame.insert(0, "budget_rate", budget)
    frame.insert(0, "scenario", scenario)
    frame.insert(0, "generator", generator)
    return frame, time.perf_counter() - start


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block", choices=list(BLOCKS), required=True)
    parser.add_argument(
        "--stage",
        choices=["wp1", "wp4", "misaligned", "null", "confirm"],
        required=True,
    )
    parser.add_argument("--frozen", help="RAEA configuration name frozen after WP4")
    parser.add_argument("--budgets", default="0.02,0.05,0.10,0.20")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--chunk", type=int, default=100, help="streams per job")
    args = parser.parse_args()
    generator, seeds = BLOCKS[args.block]
    out = ROOT / "outputs" / "pathwise_budget" / f"{args.stage}_{args.block}"
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite {out}")
    out.mkdir(parents=True, exist_ok=True)
    budgets = [float(b) for b in args.budgets.split(",")]
    if args.stage == "null":
        budgets = [0.05, 0.20]
    arms = arms_for(args.stage, args.frozen)
    seed_list = list(seeds)
    chunks = [
        seed_list[i : i + args.chunk] for i in range(0, len(seed_list), args.chunk)
    ]
    jobs = [
        (generator, scenario, chunk, budget, arm)
        for scenario in scenarios_for(args.stage, generator)
        for budget in budgets
        for arm in arms
        for chunk in chunks
    ]
    start = time.perf_counter()
    with ProcessPoolExecutor(args.workers) as pool:
        results = list(pool.map(_job, jobs))
    frame = pd.concat([r[0] for r in results], ignore_index=True)
    frame.to_parquet(out / "streams.parquet", index=False)
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=ROOT, text=True
    )
    manifest = {
        "stage": args.stage,
        "block": args.block,
        "generator": generator,
        "seeds": [seed_list[0], seed_list[-1]],
        "budgets": budgets,
        "arms": [a.name for a in arms],
        "frozen": args.frozen,
        "harm_mean": pb.HARM_MEAN,
        "alt_mean": pb.ALT_MEAN,
        "git_head": head,
        "dirty_paths": dirty.splitlines(),
        "wall_seconds": time.perf_counter() - start,
        "cpu_seconds_replay": float(sum(r[1] for r in results)),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "rows": len(frame),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main()
