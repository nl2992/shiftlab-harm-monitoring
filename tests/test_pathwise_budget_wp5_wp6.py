"""WP5/WP6 plumbing: the WP4 gate guard, null calibration bounds and the EIA adapter."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from shiftlab.dive import pathwise_budget as pb
from shiftlab.dive.pathwise_budget_eia import eia_arms, eia_streams

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_gated_stages_refuse_without_descriptive():
    grid = _load("run_pathwise_budget_grid")
    assert grid.WP4_GATE_PASSED is False
    for stage in ("null", "confirm"):
        with pytest.raises(SystemExit):
            grid.check_gate(stage, descriptive=False)
        grid.check_gate(stage, descriptive=True)
    grid.check_gate("wp4", descriptive=False)


def test_null_calibration_bonferroni():
    null = _load("analyze_pathwise_null")
    rows = []
    for scenario in ("N1", "N2", "N3", "N4"):
        for budget in (0.05, 0.20):
            alarms = 60 if (scenario, budget) == ("N2", 0.20) else 20
            for i in range(2000):
                rows.append(
                    {
                        "arm": "a",
                        "kind": "raea",
                        "engine": "plain",
                        "generator": "G1",
                        "scenario": scenario,
                        "budget_rate": budget,
                        "false_alarm": i < alarms,
                    }
                )
    table, gate = null.calibrate(pd.DataFrame(rows))
    assert np.isclose(table.level.iloc[0], 1 - 0.05 / 8)
    assert gate["a"]["cells"] == 8
    assert gate["a"]["worst_cell"] == ["N2", 0.20]
    # 20/2000 has an upper bound well under 5%; 60/2000 still passes; 1.0 never does.
    assert gate["a"]["passes"]
    assert null.clopper_pearson_upper(2000, 2000, 0.99) == 1.0
    assert null.clopper_pearson_upper(0, 2000, 1 - 0.05 / 8) < 0.005


def _path(n, rate, seed):
    rng = np.random.default_rng(seed)
    a = rng.random(n) < rate
    d = np.where(a, rng.uniform(-2, 3, n), 0.0)
    return SimpleNamespace(disagreement=a, paired_cost=d)


def test_eia_adapter_shapes_and_coins():
    stream, rehearsal = _path(1500, 0.1, 1), _path(900, 0.1, 2)
    s = eia_streams(stream, rehearsal, path_index=3, replicates=4)
    assert s.disagreement.shape == (4, 1500) and s.val_disagreement.shape == (4, 900)
    assert np.all(s.disagreement == stream.disagreement) and np.all(s.cost == stream.paired_cost)
    assert np.all(s.onset == -1) and np.isnan(s.expected).all()
    assert not np.allclose(s.coin[0], s.coin[1])
    again = eia_streams(stream, rehearsal, path_index=3, replicates=4)
    assert np.array_equal(s.coin, again.coin)


def test_eia_adapter_rejects_bad_costs():
    stream, rehearsal = _path(100, 0.2, 1), _path(100, 0.2, 2)
    bad = SimpleNamespace(disagreement=stream.disagreement, paired_cost=stream.paired_cost + 0.5)
    with pytest.raises(ValueError):
        eia_streams(bad, rehearsal, path_index=0, replicates=2)
    big = SimpleNamespace(
        disagreement=stream.disagreement,
        paired_cost=np.where(stream.disagreement, 9.0, 0.0),
    )
    with pytest.raises(ValueError):
        eia_streams(big, rehearsal, path_index=0, replicates=2)


def test_eia_replay_runs_on_any_length_without_overspend():
    stream, rehearsal = _path(1300, 0.15, 5), _path(700, 0.1, 6)
    s = eia_streams(stream, rehearsal, path_index=0, replicates=8)
    arms = eia_arms("raea_b40_k50", pb.RAEAConfig(reserve=0.4, kappa=0.5))
    assert not any(a.kind == "oracle" for a in arms)
    for arm in arms:
        if arm.kind == "exact_growth":
            continue  # slow; covered by the fidelity tests
        r = pb.replay(s, arm, 0.05, alt_mean=pb.ALT_MEAN)
        assert np.all(r.dollars <= r.budget + 1e-9) or arm.kind == "full_feedback"
        m = pb.stream_metrics(s, r)
        assert not m["detected"].any()
        assert np.array_equal(m["false_alarm"], r.first_alarm >= 0)
