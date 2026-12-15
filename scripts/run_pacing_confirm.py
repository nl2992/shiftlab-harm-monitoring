"""Pacing-floor confirmation; protocol docs/pacing_confirm_protocol.md (frozen first).

`one_task` is the follow-up's `one_task` with `onset` added to each row (needed for the censored summaries).
  python run_pacing_confirm.py --smoke    (10 seeds, harness check)    python run_pacing_confirm.py
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
import run_pacing_floor_followup as base

import shiftlab.dive.gated_monitor_comparison as gmc

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/pacing_confirm"
SEEDS = range(68000000, 68000200)
RULES = ("fixed", "paced_0.10", "paced_0.25", "paced_0.40")
_replay, _Pacer = gmc.replay_gated, gmc.DisagreementPacer


def one_task(task):
    seed, budget, strength = task
    inputs = {}

    def capture(**kwargs):
        inputs[kwargs["arm"]] = kwargs
        return _replay(**kwargs)

    gmc.replay_gated = capture
    try:
        records = gmc.comparison_seed("harmful_adaptation", seed, budget, "cpu", strength)
    finally:
        gmc.replay_gated = _replay
    arms = {r["arm"]: r for r in records if r["engine"] == "fixed08"}
    onset = arms["gated_ht_fixed"]["onset"]
    if onset is None:
        return []
    rows = []
    for label, arm, floor in [("fixed", "gated_ht_fixed", 0.10)] + [(f"paced_{f:.2f}", "gated_ht_paced", f) for f in base.FLOORS]:
        gmc.DisagreementPacer = base.floored_pacer(floor)
        try:
            result = _replay(**inputs[arm])
        finally:
            gmc.DisagreementPacer = _Pacer
        alarm, processed = result.first_alarm, len(result.increments)
        detected = alarm is not None and alarm >= onset
        if floor == 0.10:
            assert alarm == arms[arm]["first_alarm"] and processed == arms[arm]["processed"]
        rows.append(dict(seed=seed, budget_rate=budget, strength=strength, rule=label, onset=onset, detected=detected,
                         false_alarm=alarm is not None and alarm < onset,
                         censored_delay=alarm - onset if detected else max(0, 2400 - onset),
                         processed=processed, stop_after_onset=max(0, processed - onset),
                         window=max(0, 2400 - onset), labels=int(result.queried.sum())))
    return rows


def km_rmst(time, event, horizon):
    """Kaplan-Meier restricted mean time to detection up to `horizon`; censored = monitor stopped without alarm."""
    t, e = np.asarray(time, float), np.asarray(event, bool)
    order = np.argsort(np.where(e, t, t + 1e-9), kind="stable")
    t, e = np.minimum(t[order], horizon), e[order]
    surv, last, area, at_risk = 1.0, 0.0, 0.0, len(t)
    for ti, ei in zip(t, e):
        area += surv * (ti - last)
        last = ti
        if ti >= horizon:
            return float(area)
        if ei:
            surv *= 1 - 1 / at_risk
        at_risk -= 1
    return float(area + surv * (horizon - last))


def analyse(data):
    boot = np.random.default_rng(20261215)
    cells = []
    for (strength, budget, rule), c in data.groupby(["strength", "budget_rate", "rule"]):
        horizon = float(c.window.median())
        t = np.where(c.detected, c.censored_delay, np.minimum(c.stop_after_onset, c.window))
        km = km_rmst(t, c.detected.to_numpy(), horizon)
        cells.append(dict(strength=strength, budget=budget, rule=rule, n=len(c), detect=c.detected.mean(),
                          rmst=c.censored_delay.mean(), rmst_km=km,
                          delay_given_detect=c.censored_delay[c.detected].mean() if c.detected.any() else np.nan,
                          horizon=c.processed.mean(), labels=c.labels.mean(), pre_onset=int(c.false_alarm.sum())))
    table = pd.DataFrame(cells)

    def paired(strength, budget, a, b, col):
        cell = data[(data.strength == strength) & (data.budget_rate == budget)]
        x = cell[cell.rule == a].set_index("seed")[col]
        y = cell[cell.rule == b].set_index("seed")[col].reindex(x.index)
        d = (x - y).to_numpy(float)
        idx = boot.integers(len(d), size=(10000, len(d)))
        return float(d.mean()), float(np.quantile(d[idx].mean(axis=1), 0.05)), len(d)

    claims = []
    for s in sorted(data.strength.unique()):
        for b in (0.10, 0.20):
            claims.append(("P1", s, b, *paired(s, b, "paced_0.10", "fixed", "censored_delay")))
        claims.append(("P2", s, 0.05, *paired(s, 0.05, "paced_0.10", "fixed", "processed")))
        claims.append(("P3a", s, 0.10, *paired(s, 0.10, "paced_0.10", "paced_0.40", "censored_delay")))
        claims.append(("P3b", s, 0.05, *paired(s, 0.05, "paced_0.40", "fixed", "processed")))
    ct = pd.DataFrame(claims, columns=["claim", "strength", "budget", "mean_diff", "lower_bound", "n"])
    ct["met"] = ct.lower_bound > 0
    return table, ct


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    seeds = range(68100000, 68100010) if args.smoke else SEEDS  # smoke seeds are separate and never used for results
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = [(seed, b, s) for s in base.STRENGTHS for b in base.BUDGETS for seed in seeds]
    with ProcessPoolExecutor(args.workers, mp_context=get_context("spawn")) as pool:
        rows = [r for block in pool.map(one_task, tasks, chunksize=2) for r in block]
    data = pd.DataFrame(rows)
    name = "smoke" if args.smoke else "results"
    data.to_parquet(OUT / f"{name}_streams.parquet", index=False)
    table, ct = analyse(data)
    table.to_csv(OUT / f"{name}_by_cell.csv", index=False)
    ct.to_csv(OUT / f"{name}_claims.csv", index=False)
    pd.set_option("display.width", 220)
    print(table.round(2).to_string(index=False)); print(ct.round(2).to_string(index=False))
    print({k: bool(v.met.all()) for k, v in ct.groupby("claim")})


if __name__ == "__main__":
    main()
