"""R1 Exp C stress transforms (docs/kdd_expc2_protocol.md): proxies and misestimated disagreement rate."""
from __future__ import annotations
from dataclasses import replace
import numpy as np
from .burst import Stream


def with_proxy(st: Stream, corr: float, seed: int) -> Stream:
    """Proxy for each event: corr * (+1 if the paired cost is a harmful draw, -1 otherwise) + sqrt(1-corr^2) * N(0,1).
    corr = 0 is an uninformative proxy. Defined on all events; only disagreement events matter."""
    rng = np.random.default_rng([seed, 7])
    y = np.where(st.cost > 0, 1.0, -1.0)
    return replace(st, proxy=corr * y + np.sqrt(1 - corr ** 2) * rng.standard_normal(len(y)))


def with_noisy_rho(st: Stream, k: int | None = None, scale: float = 1.0, seed: int = 0) -> Stream:
    """Policies see a warm-up of the last k events only (noisy estimate) and/or a rate scaled by `scale`
    (<1 thins disagreements, >1 duplicates them) -- a misestimated disagreement rate at deployment start."""
    rng = np.random.default_rng([seed, 11])
    v = st.val_disagree.copy()
    if scale < 1:
        v = v & (rng.random(len(v)) < scale)
    elif scale > 1:
        v = v | (rng.random(len(v)) < (scale - 1) * v.mean())
    vp = st.val_price
    if k is not None:
        v, vp = v[-k:], vp[-k:]
    return replace(st, val_disagree=v, val_price=vp)


def make_delays(mech: str, st, mean: float, seed: int) -> np.ndarray:
    """Per-event label reveal delays (Phase 4). mech: constant | geometric | bursty | tariff | outcome.
    constant/geometric/bursty are exogenous (independent of labels); tariff depends on the free tariff only (both satisfy ND);
    outcome depends on the realised cost and VIOLATES ND (stress test): costly (harmful) outcomes are revealed after 0.2*mean,
    benign ones after 1.8*mean, so the revealed set is outcome-selected."""
    n = len(st.disagree); rng = np.random.default_rng(seed)
    if mech == "constant":
        return np.full(n, int(round(mean)), dtype=int)
    if mech == "geometric":
        p = 1.0 / (1.0 + mean)
        return (rng.geometric(p, n) - 1).astype(int)
    if mech == "bursty":  # two-state congestion chain independent of labels: delay mean 0.2*mean (calm) or 3*mean (congested)
        state = np.zeros(n, dtype=int); s = 0
        for t in range(n):
            if rng.random() < (0.01 if s == 0 else 0.03):
                s = 1 - s
            state[t] = s
        m = np.where(state == 1, 3.0 * mean, 0.2 * mean)
        return rng.poisson(m).astype(int)
    if mech == "tariff":
        return np.round(mean * st.price / max(float(np.mean(st.val_price)), 1e-9)).astype(int)
    if mech == "outcome":
        return np.where(st.cost > 0, int(round(0.2 * mean)), int(round(1.8 * mean))).astype(int)
    raise ValueError(mech)
