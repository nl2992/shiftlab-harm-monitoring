"""WP5 null calibration for Paper 3 (charter Section 8 and amendment A3.3).

Reads ``outputs/pathwise_budget/null_<block>/streams.parquet`` and, per arm, null cell and
budget, reports the false-alarm count and an exact one-sided Clopper-Pearson upper bound. An arm
passes when every bound at level ``1 - 0.05 / n_cells`` (Bonferroni over its cells; 4 null cells
by 2 budgets = 8 in the registered run) is at most 5%. Writes ``null_calibration.csv`` and
``null_gate.json`` next to the input.

Usage: python scripts/analyze_pathwise_null.py outputs/pathwise_budget/null_null
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from scipy.stats import beta

LIMIT = 0.05
FAMILY_ALPHA = 0.05


def clopper_pearson_upper(k: int, n: int, level: float) -> float:
    """Exact one-sided upper confidence bound for a binomial proportion."""
    if n <= 0:
        raise ValueError("need at least one stream")
    if k >= n:
        return 1.0
    return float(beta.ppf(level, k + 1, n - k))


def calibrate(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    keys = ["arm", "kind", "engine", "generator", "scenario", "budget_rate"]
    table = (
        frame.groupby(keys, sort=True)
        .agg(n=("false_alarm", "size"), false_alarms=("false_alarm", "sum"))
        .reset_index()
    )
    cells = table.groupby("arm").size()
    table["level"] = [1 - FAMILY_ALPHA / cells[a] for a in table.arm]
    table["rate"] = table.false_alarms / table.n
    table["upper"] = [
        clopper_pearson_upper(int(k), int(n), lv)
        for k, n, lv in zip(table.false_alarms, table.n, table.level, strict=True)
    ]
    table["within_limit"] = table.upper <= LIMIT
    gate = {
        arm: {
            "cells": len(part),
            "level": float(part.level.iloc[0]),
            "worst_upper": float(part.upper.max()),
            "worst_cell": part.loc[part.upper.idxmax(), ["scenario", "budget_rate"]].tolist(),
            "passes": bool(part.within_limit.all()),
        }
        for arm, part in table.groupby("arm")
    }
    return table, gate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    frame = pd.read_parquet(args.run / "streams.parquet")
    if (frame.onset >= 0).any():
        raise ValueError("null calibration needs streams without an onset")
    manifest = json.loads((args.run / "manifest.json").read_text(encoding="utf-8"))
    table, gate = calibrate(frame)
    table.to_csv(args.run / "null_calibration.csv", index=False)
    out = {
        "descriptive": bool(manifest.get("descriptive", False)),
        "wp4_gate_passed": bool(manifest.get("wp4_gate_passed", False)),
        "limit": LIMIT,
        "arms": gate,
    }
    (args.run / "null_gate.json").write_text(json.dumps(out, indent=2) + "\n")
    with pd.option_context("display.width", 200, "display.max_rows", 400):
        print(table.round(4).to_string(index=False))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
