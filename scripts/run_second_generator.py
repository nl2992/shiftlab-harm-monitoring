"""Gain and alarm-time predictions on a second stream generator (docs/second_generator_protocol.md).

Run, in this order, with PYTHONPATH=src:.:scripts OMP_NUM_THREADS=1:
    python scripts/run_second_generator.py --predict   # pilot paths only, saved once
    python scripts/run_second_generator.py             # test streams
    python scripts/run_second_generator.py --confirm   # fresh test block, same predictions
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from analyze_gated_monitor_comparison import paired_bootstrap
from predict_alarm_time import alarm_time, stake_growth
from run_gain_vs_disagreement import BUDGETS, FLOOR, one_stake_ratio
from scipy.special import expit

from shiftlab.dive.experiment import _binary_cost, _synthetic_label_costs
from shiftlab.dive.gated_monitor_comparison import paired_growth, replay_gated

OUT = Path(__file__).resolve().parents[1] / "outputs/second_generator"
SETTINGS = {"G": (0.35, 1.5), "H": (0.40, 0.75), "I": (0.30, 1.5), "J": (0.40, 1.5), "N": (0.35, 0.0)}
PILOT_SEEDS, TEST_SEEDS = range(64100000, 64100100), range(64200000, 64200100)
CONFIRM_OUT = OUT.with_name("second_generator_confirm")
CONFIRM_SEEDS = range(64300000, 64300100)
ARMS = ("gated_ht_paced", "uniform_ht")


def stream(setting: str, seed: int):
    """Features, disagreements, paired costs and tariffs for the whole 3200-event stream."""
    tau, delta = SETTINGS[setting]
    rng = np.random.default_rng(seed)
    x = rng.standard_t(5, (3200, 3)) / np.sqrt(5 / 3)  # the last column only prices labels
    score = x[:, 0] + 0.6 * np.sin(2 * x[:, 1]) - 0.5
    probability = expit(score / 0.25)
    harm = delta * np.exp(-5 * np.abs(score)) * (np.arange(3200) >= 1600)
    y = rng.random(3200) < expit((score + harm) / 0.25)
    deployed = (probability >= tau).astype(int)
    reference = (probability >= 1 / 6).astype(int)
    cost = _binary_cost(deployed, y, 5.0, 1.0) - _binary_cost(reference, y, 5.0, 1.0)
    return x, deployed != reference, cost, _synthetic_label_costs(x)


def one_task(task: tuple) -> dict:
    setting, budget, seed = task
    x, active, cost, tariffs = stream(setting, seed)
    coins = np.random.default_rng(seed + 9_173).random(2400)
    onset = None if setting == "N" else 800
    row = {"setting": setting, "budget_rate": budget, "seed": seed}
    row["disagreement_post"] = float(active[1600:].mean())
    results = []
    for arm, queryable, name in (
        ("gated_ht_paced", active, "gated"),
        ("gated_ht_fixed", np.ones_like(active), "uniform"),
    ):
        result = replay_gated(
            arm=arm,
            x=x[800:],
            paired_cost=cost[800:],
            disagreement=queryable[800:],
            tariffs=tariffs[800:],
            uniforms=coins,
            validation_disagreement=queryable[400:800],
            validation_tariffs=tariffs[400:800],
            budget_rate=budget,
        )
        alarm = result.first_alarm
        detected = alarm is not None and onset is not None and alarm >= onset
        row[f"{name}_detected"] = detected
        row[f"{name}_false_alarm"] = alarm is not None and (onset is None or alarm < onset)
        row[f"{name}_delay"] = None if onset is None else (alarm - onset if detected else 1600)
        row[f"{name}_labels"] = int(result.queried.sum())
        results.append(result)
    gains = [r.component_log_gains for r in results]
    pair = paired_growth(*gains, onset)
    for name, own, key in zip(("gated", "uniform"), gains, ("first", "second"), strict=True):
        row[f"{name}_growth"] = pair[key]
        row[f"{name}_stake_growth"] = (
            None if onset is None else own[onset : pair["prefix"]].mean(axis=0).tolist()
        )
    return row


def predict() -> pd.DataFrame:
    rows = []
    for setting in ("G", "H", "I", "J"):
        paths = [stream(setting, seed)[1:3] for seed in PILOT_SEEDS]
        periods = [slice(800, 1600), slice(1600, 3200)]
        rho = [np.mean([a[p].mean() for a, _ in paths]) for p in periods]
        for budget in BUDGETS:
            for arm in ARMS:
                gated = arm == "gated_ht_paced"
                growth = []
                for period, share in zip(periods, rho, strict=True):
                    q = min(1.0, max(FLOOR, budget / share)) if gated else budget
                    growth.append(
                        np.mean(
                            [
                                stake_growth(
                                    a[period] if gated else np.ones_like(a[period]),
                                    c[period],
                                    q,
                                    5 / q + 0.1,
                                )
                                for a, c in paths
                            ],
                            axis=0,
                        )
                    )
                rows.append(
                    {
                        "setting": setting,
                        "budget_rate": budget,
                        "arm": arm,
                        "rho_pilot": rho[1],
                        "predicted_delay": alarm_time(*growth),
                    }
                )
    return pd.DataFrame(rows)


def summarise(frame: pd.DataFrame, predictions: pd.DataFrame):
    gain, timing = [], []
    for (setting, budget), cell in frame.groupby(["setting", "budget_rate"]):
        rho = float(cell.disagreement_post.mean())
        row = {"setting": setting, "budget_rate": budget, "rho_post": rho}
        for name in ("gated", "uniform"):
            row[f"{name}_detection"] = cell[f"{name}_detected"].mean()
            row[f"{name}_median_delay"] = cell[f"{name}_delay"].astype(float).median()
            row[f"{name}_labels"] = cell[f"{name}_labels"].mean()
            row[f"{name}_false_alarms"] = int(cell[f"{name}_false_alarm"].sum())
        if setting != "N":
            predicted = min(1.0, max(FLOOR, budget / rho)) / budget
            ratio = paired_bootstrap(cell.gated_growth, cell.uniform_growth, ratio=True)
            pooled = one_stake_ratio(
                np.stack(cell.gated_stake_growth.to_numpy()),
                np.stack(cell.uniform_stake_growth.to_numpy()),
            )
            row |= {"predicted": predicted, "measured": ratio["estimate"]}
            row |= {"lower": ratio["lower_95_two_sided"], "upper": ratio["upper_95_two_sided"]}
            row |= pooled
            row["within_15pct"] = bool(abs(row["measured"] / predicted - 1) <= 0.15)
            row["pooled_within_15pct"] = bool(abs(row["pooled"] / predicted - 1) <= 0.15)
            for arm, name in zip(ARMS, ("gated", "uniform"), strict=True):
                t = predictions.set_index(["setting", "budget_rate", "arm"]).predicted_delay[
                    (setting, budget, arm)
                ]
                detection, delay = row[f"{name}_detection"], row[f"{name}_median_delay"]
                met = None
                if t <= 800:
                    met = bool(detection >= 0.8 and abs(delay / t - 1) <= 0.25)
                elif t > 1600:
                    met = bool(detection < 0.5)
                timing.append(
                    {
                        "setting": setting,
                        "budget_rate": budget,
                        "arm": arm,
                        "predicted_delay": t,
                        "detection": detection,
                        "median_delay": delay,
                        "met": met,
                    }
                )
        gain.append(row)
    return pd.DataFrame(gain), pd.DataFrame(timing)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predict", action="store_true")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    out, seeds = (CONFIRM_OUT, CONFIRM_SEEDS) if args.confirm else (OUT, TEST_SEEDS)
    out.mkdir(parents=True, exist_ok=True)
    saved = OUT / "predictions.csv"
    if args.predict:
        if saved.exists():
            raise FileExistsError(f"refusing to overwrite {saved}")
        table = predict()
        table.to_csv(saved, index=False)
        print(table.to_string(index=False))
        return
    predictions = pd.read_csv(saved)
    tasks = [(s, b, seed) for s in SETTINGS for b in BUDGETS for seed in seeds]
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        frame = pd.DataFrame(pool.map(one_task, tasks, chunksize=4))
    frame.to_parquet(out / "streams.parquet", index=False)
    gain, timing = summarise(frame, predictions)
    gain.to_csv(out / "gain.csv", index=False)
    timing.to_csv(out / "alarm_time.csv", index=False)
    print(gain.to_string(index=False))
    print(timing.to_string(index=False))
    harm = gain[gain.setting != "N"]
    print("gain within 15%:", int(harm.within_15pct.sum()), int(harm.pooled_within_15pct.sum()))
    print("alarm time met:", int(timing.met.eq(True).sum()), "of", int(timing.met.notna().sum()))


if __name__ == "__main__":
    main()
