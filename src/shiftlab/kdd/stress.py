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
