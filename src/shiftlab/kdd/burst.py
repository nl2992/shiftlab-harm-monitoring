"""Disagreement-burst benchmark: disagreement frequency and harm are controlled separately.

Per event: A_t ~ disagreement indicator with rate rho_t. On a disagreement the paired cost is
+c (false negative of the deployed policy, prob p_t) or -1 (false positive). On agreement the
paired cost is exactly 0. Mean paired cost per event is e_t = rho_t * (p_t*(c+1) - 1); p_t is
solved from the target excess e_t so harm is set directly, independent of rho_t.
Null of the monitor: E[cost_t | past] <= eps. Evaluator truth (rho, e) is never given to a policy.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

EPS = 0.1
HARM_LEVELS = {"weak": 1.4 * EPS, "moderate": 2.0 * EPS, "strong": 3.0 * EPS}
NULL_EXCESS = 0.05
BOUNDARY_NULLS = ("boundary_null", "boundary_burst")  # excess exactly eps: E[V|past]=0 (validity checks only)
SCENARIOS = (
    "stable_null",
    "benign_burst",
    "silent_deterioration",
    "harmful_burst",
    "transient_harmful_burst",
    "recurring_bursts",
    "gradual_deterioration",
)


@dataclass(frozen=True)
class StreamSpec:
    scenario: str
    family: str = "A"  # A: iid arrivals, c=5. B: Markov-clustered arrivals, c=4, random tariffs.
    n: int = 2400
    n_val: int = 400
    rho0: float = 0.08
    rho1: float = 0.41
    onset_frac: float = 0.5
    harm: str = "moderate"
    duration: int = 400  # transient burst length / recurring burst length
    period: int = 600  # recurring period
    ramp: int = 600  # gradual ramp length
    phi: float = 0.8  # family B persistence of the arrival process
    benign_len: int = 0  # regime scenario: length of the benign disagreement burst that precedes the harm

    @property
    def cmax(self) -> float:
        return 5.0 if self.family == "A" else 4.0  # families B and C: c = 4

    @property
    def onset(self) -> int:
        return int(round(self.onset_frac * self.n))


@dataclass
class Stream:
    spec: StreamSpec
    disagree: np.ndarray  # monitored horizon
    cost: np.ndarray  # paired cost, 0 on agreement
    price: np.ndarray  # label tariff
    coins: np.ndarray  # query uniforms
    val_disagree: np.ndarray
    val_price: np.ndarray
    rho: np.ndarray  # evaluator truth
    excess: np.ndarray  # evaluator truth: expected paired cost per event
    onset: int | None  # first event with excess > EPS (None for null scenarios)
    proxy: np.ndarray | None = None  # optional per-event side signal observed before the label decision (R1 Exp C / V4)
    max_price: float | None = None  # DECLARED maximum tariff (P0.5); None = legacy inference from the realised stream


def schedule(spec: StreamSpec) -> tuple[np.ndarray, np.ndarray]:
    """(rho_t, e_t) over the monitored horizon."""
    n, t0 = spec.n, spec.onset
    t = np.arange(n)
    rho = np.full(n, spec.rho0)
    e = np.full(n, NULL_EXCESS)
    hi = HARM_LEVELS[spec.harm]
    after = t >= t0
    s = spec.scenario
    if s == "stable_null":
        pass
    elif s == "boundary_null":
        e[:] = EPS
    elif s == "boundary_burst":
        e[:] = EPS
        rho[after] = spec.rho1
    elif s == "benign_burst":
        rho[after] = spec.rho1
    elif s == "silent_deterioration":
        e[after] = hi
    elif s == "harmful_burst":
        rho[after] = spec.rho1
        e[after] = hi
    elif s == "transient_harmful_burst":
        w = after & (t < t0 + spec.duration)
        rho[w] = spec.rho1
        e[w] = hi
    elif s == "recurring_bursts":
        w = after & (((t - t0) % spec.period) < spec.duration)
        rho[w] = spec.rho1
        e[w] = hi
    elif s == "benign_then_harm":  # R1 Exp C: an earlier benign intervention burst, then a harmful burst
        w = (t >= int(0.2 * n)) & (t < t0)
        rho[w] = spec.rho1
        rho[after] = spec.rho1
        e[after] = hi
    elif s == "repeated_benign_then_harm":  # tracker 3 T07: three 200-event benign bursts, then a persistent harmful burst
        for k in range(3):
            a = int((0.1 + 0.15 * k) * n)
            rho[(t >= a) & (t < min(a + 200, t0))] = spec.rho1
        rho[after] = spec.rho1
        e[after] = hi
    elif s == "benign_then_silent":  # tracker 3 T07: a benign disagreement burst, then excess harm with NO disagreement change
        rho[(t >= int(0.2 * n)) & (t < t0)] = spec.rho1
        e[after] = hi
    elif s == "regime_harm":  # protocol 10: a benign burst of benign_len events ending 200 events before onset, then a transient harmful burst of `duration` events
        b1 = max(0, t0 - 200); b0 = max(0, b1 - spec.benign_len)
        rho[(t >= b0) & (t < b1)] = spec.rho1
        w = after & (t < t0 + spec.duration)
        rho[w] = spec.rho1
        e[w] = hi
    elif s == "harm_recover_harm":  # R1 Exp C: harmful burst, recovery, second harmful burst
        d = spec.duration
        w1 = after & (t < t0 + d)
        w2 = t >= t0 + 2 * d
        rho[w1 | w2] = spec.rho1
        e[w1 | w2] = hi
    elif s == "gradual_deterioration":
        f = np.clip((t - t0) / spec.ramp, 0, 1) * after
        rho = spec.rho0 + f * (spec.rho1 - spec.rho0)
        e = NULL_EXCESS + f * (hi - NULL_EXCESS)
    else:
        raise ValueError(f"unknown scenario {s}")
    return rho, e


def _p_from_excess(rho: np.ndarray, e: np.ndarray, c: float) -> np.ndarray:
    p = (1 + e / rho) / (c + 1)
    if np.any(p < 0) or np.any(p > 1):
        raise ValueError("target excess infeasible for this disagreement rate")
    return p


def _arrivals(rng, rho: np.ndarray, family: str, phi: float, return_pr: bool = False):
    n = len(rho)
    if family == "A":
        return rng.random(n) < rho
    # Markov-clustered with time-varying marginal rho_t: P(A_t=1|A_{t-1}) = (1-phi)rho_t + phi*A_{t-1}
    a = np.zeros(n, dtype=bool)
    prs = np.zeros(n)
    u = rng.random(n)
    prev = False
    for i in range(n):
        pr = (1 - phi) * rho[i] + phi * float(prev)
        prs[i] = pr
        prev = bool(u[i] < pr)
        a[i] = prev
    return (a, prs) if return_pr else a


def make_stream(spec: StreamSpec, seed: int, tariffs: str = "unit") -> Stream:
    """Generate one stream. ``tariffs``: 'unit' (price 1) or 'variable' (U[0.5,2.5])."""
    rng = np.random.default_rng(seed)
    rho, e = schedule(spec)
    c = spec.cmax
    if spec.family == "C":
        # Clustered arrivals whose label law is set from the CONDITIONAL arrival probability given the past, so that
        # E[C_t | H_{t-1}] = min(e_t, c * pr_t) <= e_t: the eventwise conditional null holds by design (Phase 4 / D2).
        a, pr = _arrivals(rng, rho, spec.family, spec.phi, return_pr=True)
        p = np.clip((1 + e / np.maximum(pr, 1e-9)) / (c + 1), 0.0, 1.0)
    else:
        p = _p_from_excess(rho, e, c)
        a = _arrivals(rng, rho, spec.family, spec.phi)
    y = rng.random(spec.n) < p
    cost = np.where(a, np.where(y, c, -1.0), 0.0)
    nv = spec.n_val
    rho_v = np.full(nv, spec.rho0)
    val_a = _arrivals(rng, rho_v, spec.family, spec.phi)
    if tariffs == "heavy":  # Protocol 16 (out-of-family): heavy-tailed tariffs, lognormal clipped to [0.25, 8]
        price = np.clip(rng.lognormal(0.0, 0.8, spec.n), 0.25, 8.0)
        val_price = np.clip(rng.lognormal(0.0, 0.8, nv), 0.25, 8.0)
    elif tariffs == "variable" or spec.family in ("B", "C"):
        price = rng.uniform(0.5, 2.5, spec.n)
        val_price = rng.uniform(0.5, 2.5, nv)
    else:
        price, val_price = np.ones(spec.n), np.ones(nv)
    harm_idx = np.flatnonzero(e > EPS + 1e-12)
    return Stream(
        spec, a, cost, price, rng.random(spec.n), val_a, val_price, rho, e,
        int(harm_idx[0]) if len(harm_idx) else None,
        max_price=8.0 if tariffs == "heavy" else (2.5 if (tariffs == "variable" or spec.family in ("B", "C")) else 1.0),
    )
