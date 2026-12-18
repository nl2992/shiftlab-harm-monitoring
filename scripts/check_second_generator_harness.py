"""Check that the second-generator runner's two monitor calls reproduce earlier results.

On streams of the first generator, the gated call and the "every event is a disagreement" uniform
call must give the detections and label counts stored by the confirmation run.
Run: PYTHONPATH=src:.:scripts python scripts/check_second_generator_harness.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from gain_vs_disagreement_calculation import path
from run_gain_vs_disagreement import CONFIRM_OUT, SETTINGS

from shiftlab.decision_harm_experiment import SCENARIOS, ExperimentConfig, _generate
from shiftlab.dive.experiment import _synthetic_label_costs
from shiftlab.dive.gated_monitor_comparison import replay_gated


def main() -> None:
    mismatches = checks = 0
    for setting in ("B", "C"):
        name, strength, threshold = SETTINGS[setting]
        scenario = next(s for s in SCENARIOS if s.name == name)
        for budget in (0.05, 0.2):
            stored = pd.read_parquet(CONFIRM_OUT / "cells" / f"{setting}_{budget}.parquet")
            stored = stored[stored.arm.eq("uniform_ht")].set_index("seed")
            for seed in range(63200000, 63200008):
                config = ExperimentConfig(
                    n=3200, d=16, evaluation_seeds=1, calibration_seeds=2, calibration_start=800,
                    window=64, stride=32, alpha=0.05, eprocess_epsilon=0.1, seed_offset=seed,
                    change_fraction=0.5, device="cpu",
                )  # fmt: skip
                _, frame, _, _ = _generate(scenario, seed, config)
                x = np.stack(frame.features.to_numpy()).astype(float)
                active, cost = path(name, strength, threshold, seed, start=0)
                tariffs = _synthetic_label_costs(x)
                coins = np.random.default_rng(seed + 9_173).random(3200)[:2400]
                for arm, queryable, prefix in (
                    ("gated_ht_paced", active, "gated_"),
                    ("gated_ht_fixed", np.ones_like(active), ""),
                ):
                    result = replay_gated(
                        arm=arm, x=x[800:], paired_cost=cost[800:], disagreement=queryable[800:],
                        tariffs=tariffs[800:], uniforms=coins,
                        validation_disagreement=queryable[400:800],
                        validation_tariffs=tariffs[400:800], budget_rate=budget,
                    )  # fmt: skip
                    got = (
                        result.first_alarm is not None and result.first_alarm >= 800,
                        int(result.queried.sum()),
                    )
                    row = stored.loc[seed]
                    want = (bool(row[f"{prefix}detected"]), int(row[f"{prefix}labels"]))
                    checks += 1
                    mismatches += got != want
    print(f"mismatches {mismatches} of {checks}")


if __name__ == "__main__":
    main()
