"""Summarise a Paper 3 run and evaluate the charter's gates.

Usage: python scripts/analyze_pathwise_budget.py outputs/pathwise_budget/<stage>_<block>
Writes summary.csv, comparisons.csv and gates.json next to streams.parquet.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta as beta_dist

from shiftlab.dive.pathwise_budget import INCUMBENT_KINDS

PRIMARY = ("S3", 0.05)
NON_DEGRADATION = ("S1", "S2", "S5", "S7")


def clopper_pearson_upper(k: int, n: int, level: float = 0.95) -> float:
    return 1.0 if k >= n else float(beta_dist.ppf(level, k + 1, n - k))


def clopper_pearson_lower(k: int, n: int, level: float = 0.95) -> float:
    return 0.0 if k <= 0 else float(beta_dist.ppf(1 - level, k, n - k + 1))


def summarise(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for key, g in frame.groupby(
        ["generator", "scenario", "budget_rate", "arm"], sort=False
    ):
        k, n = int(g.detected.sum()), len(g)
        fa = int(g.false_alarm.sum())
        rows.append(
            {
                **dict(
                    zip(
                        ["generator", "scenario", "budget_rate", "arm"],
                        key,
                        strict=True,
                    )
                ),
                "kind": g.kind.iloc[0],
                "engine": g.engine.iloc[0],
                "n": n,
                "detection": k / n,
                "detection_lo": clopper_pearson_lower(k, n),
                "detection_hi": clopper_pearson_upper(k, n),
                "false_alarm": fa / n,
                "false_alarm_upper95": clopper_pearson_upper(fa, n),
                "restricted_mean_delay": g.restricted_delay.mean(),
                "median_delay_detected": g.delay.median(),
                "labels": g.labels.mean(),
                "dollars": g.dollars.mean(),
                "budget": g.budget.mean(),
                "monitored_fraction": g.monitored_fraction.mean(),
                "exhausted_before_onset": float(
                    np.mean((g.onset >= 0) & (g.monitored_fraction * 3200 <= g.onset))
                )
                if (g.onset >= 0).any()
                else np.nan,
                "harm_exposure": g.harm_exposure.mean(),
                "q_mean_post_onset": g.q_mean_post_onset.mean(),
            }
        )
    return pd.DataFrame(rows)


def strongest_incumbent(summary: pd.DataFrame) -> pd.DataFrame:
    inc = summary[summary.kind.isin(INCUMBENT_KINDS)].copy()
    inc = inc.sort_values(
        ["detection", "restricted_mean_delay"], ascending=[False, True]
    )
    return inc.groupby(["generator", "scenario", "budget_rate"], sort=False).head(1)


def paired(frame, cell, arm, comparator, rng, reps=2000):
    g, s, b = cell
    sel = frame[
        (frame.generator == g) & (frame.scenario == s) & (frame.budget_rate == b)
    ]
    a = sel[sel.arm == arm].set_index("seed").sort_index()
    c = sel[sel.arm == comparator].set_index("seed").sort_index()
    if not a.index.equals(c.index):
        raise RuntimeError("arms were not run on the same streams")
    diffs = {
        "detection": a.detected.astype(float).to_numpy()
        - c.detected.astype(float).to_numpy(),
        "restricted_delay": a.restricted_delay.to_numpy()
        - c.restricted_delay.to_numpy(),
        "dollars": a.dollars.to_numpy() - c.dollars.to_numpy(),
    }
    n = len(a)
    idx = rng.integers(0, n, size=(reps, n))
    out = {}
    for name, d in diffs.items():
        if np.all(np.isnan(d)):
            continue
        boot = np.nanmean(d[idx], axis=1)
        out[f"{name}_diff"] = float(np.nanmean(d))
        out[f"{name}_lo"], out[f"{name}_hi"] = (
            float(x) for x in np.quantile(boot, [0.025, 0.975])
        )
    base_rmd = float(c.restricted_delay.mean())
    base_dollars = float(c.dollars.mean())
    out["restricted_delay_rel"] = (
        out.get("restricted_delay_diff", np.nan) / base_rmd if base_rmd else np.nan
    )
    out["dollars_rel"] = out["dollars_diff"] / base_dollars if base_dollars else np.nan
    return out


def primary_met(row: dict) -> list[str]:
    met = []
    if row["detection_diff"] >= 0.08:
        met.append("detection +8pp")
    if (
        row.get("restricted_delay_rel", np.nan) <= -0.15
        and row["detection_diff"] >= -0.03
    ):
        met.append("restricted delay -15%")
    if abs(row["detection_diff"]) <= 0.03 and row["dollars_rel"] <= -0.10:
        met.append("same detection, -10% dollars")
    return met


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    frame = pd.read_parquet(args.run / "streams.parquet")
    summary = summarise(frame)
    summary.to_csv(args.run / "summary.csv", index=False)
    best = strongest_incumbent(summary)
    rng = np.random.default_rng(65_000_001)
    candidates = sorted(set(summary.arm[summary.kind == "raea"]))
    rows = []
    for _, cell in best.iterrows():
        key = (cell.generator, cell.scenario, cell.budget_rate)
        for arm in candidates:
            stats = paired(frame, key, arm, cell.arm, rng)
            rows.append(
                {
                    "generator": key[0],
                    "scenario": key[1],
                    "budget_rate": key[2],
                    "arm": arm,
                    "comparator": cell.arm,
                    **stats,
                }
            )
    comparisons = pd.DataFrame(rows)
    gates: dict = {
        "strongest_incumbent": best[
            ["generator", "scenario", "budget_rate", "arm", "detection"]
        ].to_dict("records")
    }
    if len(comparisons):
        comparisons["primary_criteria_met"] = [
            ";".join(primary_met(r)) for r in comparisons.to_dict("records")
        ]
        comparisons.to_csv(args.run / "comparisons.csv", index=False)
        verdict = {}
        for arm in candidates:
            mine = comparisons[comparisons.arm == arm]
            prim = mine[
                (mine.scenario == PRIMARY[0]) & (mine.budget_rate == PRIMARY[1])
            ]
            degr = mine[mine.scenario.isin(NON_DEGRADATION)]
            verdict[arm] = {
                "primary": prim.primary_criteria_met.tolist(),
                "worst_non_degradation_detection_diff": float(degr.detection_diff.min())
                if len(degr)
                else None,
                "passes": bool(len(prim) and prim.primary_criteria_met.iloc[0])
                and (not len(degr) or float(degr.detection_diff.min()) >= -0.03),
            }
        gates["raea"] = verdict
    (args.run / "gates.json").write_text(
        json.dumps(gates, indent=2, default=float) + "\n"
    )
    with pd.option_context("display.width", 200, "display.max_rows", 400):
        cols = [
            "scenario",
            "budget_rate",
            "arm",
            "detection",
            "restricted_mean_delay",
            "dollars",
            "monitored_fraction",
            "exhausted_before_onset",
            "false_alarm",
        ]
        print(summary[cols].round(3).to_string(index=False))
        if len(comparisons):
            print(comparisons.round(3).to_string(index=False))
    print(json.dumps(gates.get("raea", {}), indent=2, default=float))


if __name__ == "__main__":
    main()
