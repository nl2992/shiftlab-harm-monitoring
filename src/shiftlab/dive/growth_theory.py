"""Exact expected log-growth of the Horvitz-Thompson monitor increment.

One event contributes Z = -eps + L*A*D/q with A the disagreement indicator, L a predictable
Bernoulli(q) label coin and D the paired cost difference (zero on agreements). The wealth
factor is 1 + lam*Z. Uniform labelling is the same expression with every event treated as a
disagreement (A=1 always, D may be zero) and q = r.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar


def _check(rho: float, q: float, eps: float, d: np.ndarray) -> np.ndarray:
    d = np.asarray(d, dtype=float)
    if d.ndim != 1 or not len(d) or not np.isfinite(d).all():
        raise ValueError("d must be a nonempty finite vector (cost differences given disagreement)")
    if not 0 <= rho <= 1 or not 0 < q <= 1 or not np.isfinite(eps) or eps < 0:
        raise ValueError("need 0<=rho<=1, 0<q<=1, eps>=0")
    return d


def stake_limit(q: float, eps: float, d: np.ndarray) -> float:
    """Largest lam with 1 + lam*Z > 0 for every attainable Z."""
    worst = max(eps, float(np.max(eps - np.asarray(d) / q)))
    return 1.0 / worst if worst > 0 else np.inf


def log_growth(lam: float, *, rho: float, q: float, eps: float, d: np.ndarray) -> float:
    """E log(1 + lam*Z) for one event, exactly, over the empirical law of d given disagreement."""
    d = _check(rho, q, eps, d)
    if not 0 <= lam < stake_limit(q, eps, d):
        raise ValueError("stake outside the admissible range")
    unqueried = 1.0 - rho * q  # agreement, or disagreement without a label
    return float(unqueried * np.log1p(-lam * eps) + rho * q * np.mean(np.log1p(lam * (d / q - eps))))


def optimal_growth(*, rho: float, q: float, eps: float, d: np.ndarray) -> tuple[float, float]:
    """(max over lam of log_growth, argmax)."""
    d = _check(rho, q, eps, d)
    top = stake_limit(q, eps, d)
    hi = min(top, 1e6) * (1 - 1e-9)
    res = minimize_scalar(
        lambda lam: -log_growth(lam, rho=rho, q=q, eps=eps, d=d),
        bounds=(0.0, hi), method="bounded", options={"xatol": 1e-12},
    )
    best = max(-res.fun, 0.0)
    return (best, float(res.x)) if best > 0 else (0.0, 0.0)


def small_signal_growth(*, rho: float, q: float, eps: float, d: np.ndarray) -> float:
    """mu^2 / (2 E[Z^2]), the interior second-order approximation (zero if mu <= 0)."""
    d = _check(rho, q, eps, d)
    mu = rho * float(np.mean(d)) - eps
    second = (1 - rho * q) * eps**2 + rho * q * float(np.mean((d / q - eps) ** 2))
    return mu**2 / (2 * second) if mu > 0 else 0.0


def cumulative_growth(*, rho_t, q_t, eps: float, d_t) -> tuple[float, float]:
    """Best single stake over a horizon with time-varying (rho_t, q_t, law of d_t).

    Returns (sum of per-event expected log growth at the best common stake, that stake).
    """
    rho_t, q_t = np.asarray(rho_t, float), np.asarray(q_t, float)
    if len(rho_t) != len(q_t) or len(rho_t) != len(d_t):
        raise ValueError("rho_t, q_t and d_t must have equal length")
    top = min(stake_limit(q, eps, np.asarray(d)) for q, d in zip(q_t, d_t))
    hi = min(top, 1e6) * (1 - 1e-9)

    def total(lam: float) -> float:
        return sum(
            log_growth(lam, rho=r, q=q, eps=eps, d=d) for r, q, d in zip(rho_t, q_t, d_t)
        )

    res = minimize_scalar(lambda l: -total(l), bounds=(0.0, hi), method="bounded",
                          options={"xatol": 1e-12})
    return (max(-res.fun, 0.0), float(res.x)) if -res.fun > 0 else (0.0, 0.0)


def gated_to_uniform_ratio(*, rho: float, q: float, r: float, eps: float, d: np.ndarray):
    """Exact optimal-growth ratio, gated (rho, q) over uniform HT (all events, rate r).

    `d` is the law of D given disagreement; uniform sees D=0 with probability 1-rho.
    """
    d = _check(rho, q, eps, d)
    n_zero = int(round(len(d) * (1 - rho) / rho)) if 0 < rho < 1 else 0
    pooled = np.concatenate([d, np.zeros(n_zero)])
    g, _ = optimal_growth(rho=rho, q=q, eps=eps, d=d)
    u, _ = optimal_growth(rho=1.0, q=r, eps=eps, d=pooled)
    return (g / u if u > 0 else float("inf")), g, u


def grid_growth(stakes, bound: float, *, rho: float, q: float, eps: float, d: np.ndarray) -> float:
    """Best expected log-growth over a discrete stake grid, lam = stake / bound (as the replay does)."""
    values = [log_growth(s / bound, rho=rho, q=q, eps=eps, d=d) for s in stakes]
    return max(max(values), 0.0)
