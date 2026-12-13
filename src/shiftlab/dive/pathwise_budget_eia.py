"""WP6 adapter: EIA paired-reserve paths as Paper 3 ``Streams``.

Each registered path (respondent x window) becomes one ``Streams`` batch whose rows share the
real disagreement and paired-cost sequence and differ only in the query uniforms, so the
alarm frequency over rows is the monitor's alarm probability on that fixed path. Tariffs are
one per label (the registered EIA convention in ``eia_validity_analysis``). Validation is the
respondent's ``rehearsal_2024`` stream. The real paths have no known onset, so ``onset`` is -1
and the evaluator-only fields ``expected`` and ``rate`` are NaN; arms that read them (the
oracle) are excluded.
"""

from __future__ import annotations

import numpy as np

from shiftlab.dive import pathwise_budget as pb

EIA_TAG = 6  # generator slot in the Paper 3 seed tag; G1 = 1, G2 = 2


def eia_streams(stream, rehearsal, *, path_index: int, replicates: int) -> pb.Streams:
    """Build ``replicates`` coin replicates of one real path.

    ``stream`` and ``rehearsal`` are ``PairedReserveStream`` objects (or anything with
    ``disagreement`` and ``paired_cost`` arrays).
    """
    if replicates < 1:
        raise ValueError("replicates must be positive")
    a = np.asarray(stream.disagreement, dtype=bool)
    d = np.asarray(stream.paired_cost, dtype=float)
    if a.shape != d.shape or a.ndim != 1:
        raise ValueError("disagreement and paired_cost must be equal-length vectors")
    if np.any(d[~a] != 0):
        raise ValueError("paired cost must be zero on agreements")
    if np.any(np.abs(d) > pb.M):
        raise ValueError(f"paired cost exceeds the support bound M={pb.M}")
    val_a = np.asarray(rehearsal.disagreement, dtype=bool)
    n, length = replicates, len(a)
    coin = np.empty((n, length))
    for r in range(n):
        rng = np.random.default_rng([pb.PAPER3_TAG, EIA_TAG, path_index, r])
        coin[r] = rng.random(length)
    nan = np.full((n, length), np.nan)
    return pb.Streams(
        disagreement=np.broadcast_to(a, (n, length)).copy(),
        cost=np.broadcast_to(d, (n, length)).copy(),
        tariff=np.ones((n, length)),
        coin=coin,
        expected=nan,
        rate=nan.copy(),
        onset=np.full(n, -1),
        val_disagreement=np.broadcast_to(val_a, (n, len(val_a))).copy(),
        val_tariff=np.ones((n, len(val_a))),
        seeds=np.arange(n),
    )


def eia_arms(frozen: str, config: pb.RAEAConfig) -> list[pb.Arm]:
    """Incumbents, the frozen RAEA configuration and full feedback; no oracle (no onset)."""
    return [a for a in pb.standard_arms({frozen: config}) if a.kind != "oracle"]
