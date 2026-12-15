import numpy as np
import pytest

from shiftlab.dive import growth_theory as gt


def test_matches_monte_carlo():
    rng = np.random.default_rng(710000001)
    d = rng.normal(0.9, 0.5, size=400)
    rho, q, eps, lam = 0.2, 0.5, 0.1, 0.3
    exact = gt.log_growth(lam, rho=rho, q=q, eps=eps, d=d)
    n = 400_000
    a = rng.random(n) < rho
    l = rng.random(n) < q
    z = -eps + a * l * rng.choice(d, n) / q
    assert abs(np.mean(np.log1p(lam * z)) - exact) < 4e-4


def test_zero_at_zero_stake_and_null_gives_zero():
    d = np.array([0.1, 0.1])
    assert gt.log_growth(0.0, rho=0.3, q=1.0, eps=0.1, d=d) == 0.0
    assert gt.optimal_growth(rho=0.3, q=1.0, eps=0.5, d=d)[0] == 0.0


def test_small_signal_accurate_when_effect_is_modest():
    d = np.random.default_rng(1).normal(0.12, 0.3, 2000)
    exact, _ = gt.optimal_growth(rho=0.5, q=1.0, eps=0.01, d=d)
    approx = gt.small_signal_growth(rho=0.5, q=1.0, eps=0.01, d=d)
    assert approx / exact == pytest.approx(1.0, abs=0.1)


def test_small_signal_underestimates_large_effects():
    """Recorded finding: with large effects the optimum is bound-limited and mu^2/2E[Z^2] is 30-40% low."""
    d = np.random.default_rng(1).normal(0.45, 0.3, 2000)
    exact, lam = gt.optimal_growth(rho=0.05, q=1.0, eps=0.01, d=d)
    approx = gt.small_signal_growth(rho=0.05, q=1.0, eps=0.01, d=d)
    assert 0.5 < approx / exact < 0.8
    assert lam > 0.95 * gt.stake_limit(1.0, 0.01, d)


def test_ratio_tracks_q_over_r_for_small_signal():
    d = np.random.default_rng(2).normal(1.0, 0.8, 2000)
    rho = 0.05
    for r in (0.05, 0.2):
        q = min(1.0, r / rho)
        ratio, g, u = gt.gated_to_uniform_ratio(rho=rho, q=q, r=r, eps=0.005, d=d)
        assert g > 0 and u > 0
        assert ratio == pytest.approx(q / r, rel=0.3)


def test_cumulative_equals_sum_when_constant():
    d = np.random.default_rng(3).normal(0.8, 0.4, 200)
    g1, lam = gt.optimal_growth(rho=0.2, q=0.5, eps=0.1, d=d)
    g5, lam5 = gt.cumulative_growth(rho_t=[0.2] * 5, q_t=[0.5] * 5, eps=0.1, d_t=[d] * 5)
    assert g5 == pytest.approx(5 * g1, rel=1e-6) and lam5 == pytest.approx(lam, rel=1e-4)


def test_rejects_bad_inputs():
    with pytest.raises(ValueError):
        gt.log_growth(0.1, rho=2, q=0.5, eps=0.1, d=np.array([1.0]))
    with pytest.raises(ValueError):
        gt.log_growth(50.0, rho=0.2, q=0.5, eps=0.1, d=np.array([1.0]))


def test_grid_growth_never_exceeds_continuous_optimum():
    d = np.random.default_rng(4).normal(0.8, 0.5, 300)
    best, _ = gt.optimal_growth(rho=0.2, q=0.5, eps=0.1, d=d)
    grid = gt.grid_growth((0.05, 0.1, 0.2, 0.4, 0.8), 5 / 0.5 + 0.1, rho=0.2, q=0.5, eps=0.1, d=d)
    assert 0 <= grid <= best + 1e-12
