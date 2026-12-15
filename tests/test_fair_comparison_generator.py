import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_fair_comparison as fc  # noqa: E402


@pytest.mark.parametrize("regime,expected", [("sparse", (0.3333, 0.8333, 0.6333, 0.5)),
                                              ("high", (0.1875, 0.25, 0.225, 0.2083))])
def test_p_matches_frozen_table(regime, expected):
    got = tuple(fc.p_of(fc.RHO[regime], fc.EXCESS[k]) for k in ("before", "strong", "weak", "null_boundary"))
    assert got == pytest.approx(expected, abs=1e-4)


def test_stream_excess_and_agreement_cost_zero():
    _, active, cost, _ = fc.stream("medium", "strong", 66200001)
    assert (cost[~active] == 0).all() and set(np.unique(cost[active])) <= {-1.0, 5.0}
    assert abs(active.mean() - 0.25) < 0.03


def _replay(arm, active, regime, budget, seed):
    from shiftlab.dive.gated_monitor_comparison import replay_gated

    x, a, cost, tariffs = fc.stream(regime, "strong", seed)
    queryable = a if active else np.ones_like(a)
    coins = np.random.default_rng(seed + 9_173).random(fc.N - 800)
    return a, replay_gated(arm=arm, x=x[800:], paired_cost=cost[800:], disagreement=queryable[800:],
                           tariffs=tariffs[800:], uniforms=coins, validation_disagreement=queryable[400:800],
                           validation_tariffs=tariffs[400:800], budget_rate=budget)


@pytest.mark.parametrize("seed", [66200003, 66200004])
def test_comparator_fidelity(seed):
    """Both arms: spend within budget, queries only where allowed, uniform rate near r, propensity in range."""
    a, g = _replay("gated_ht_paced", True, "sparse", 0.05, seed)
    _, u = _replay("gated_ht_fixed", False, "sparse", 0.05, seed)
    assert not g.queried[~a[800:][: len(g.queried)]].any()
    for res in (g, u):
        assert res.dollars <= res.budget + 1e-9
    assert ((g.propensities >= 0.10 - 1e-12) & (g.propensities <= 1)).all()
    assert np.allclose(u.propensities, 0.05)
    assert u.queried.mean() == pytest.approx(0.05 / 1.0, rel=0.6)  # tariffs average near 1
    assert np.allclose(u.bounds, 5 / u.propensities + 0.1)
    assert np.allclose(g.bounds, 5 / g.propensities + 0.1)
