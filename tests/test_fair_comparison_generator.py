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
