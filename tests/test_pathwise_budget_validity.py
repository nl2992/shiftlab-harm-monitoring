"""Support bounds, agreement handling and a Monte Carlo supermartingale check (charter T1)."""

import numpy as np
import pytest

from shiftlab.dive import pathwise_budget as pb

ARMS = [a for a in pb.standard_arms() if a.kind not in {"full_feedback", "oracle"}]


def test_no_labels_on_agreements_and_support_bound():
    s = pb.generate_g1(pb.G1_SCENARIOS["S3"], range(65000000, 65000006), pb.HARM_MEAN)
    for arm in ARMS:
        r = pb.replay(s, arm, 0.10, alt_mean=pb.ALT_MEAN, record_q=True)
        assert not np.any(r.queried_path & ~s.disagreement), arm.name
        value = -pb.EPSILON + np.where(r.queried_path, s.cost / r.q_path, 0.0)
        assert np.all(np.abs(value) <= pb.M / r.q_path + pb.EPSILON + 1e-9)
        assert np.all((r.q_path > 0) & (r.q_path <= 1))


def test_mixture_matches_registered_process():
    from shiftlab.dive.eprocess import PredictableBoundMeanEProcess

    rng = np.random.default_rng(3)
    values, bounds = rng.uniform(-1, 1, 300), rng.uniform(1, 5, 300)
    values *= bounds
    ours = pb._Mixture(1)
    ref = PredictableBoundMeanEProcess(alpha=pb.ALPHA)
    for t, (v, b) in enumerate(zip(values, bounds, strict=True)):
        ours.update(t, np.array([v]), np.array([b]), np.array([True]))
        expected = ref.update(v, bound=b)
        assert ours.log_e(t + 1)[0] == pytest.approx(expected, abs=1e-10)


@pytest.mark.parametrize(
    "arm",
    [a for a in ARMS[::2] if a.kind != "exact_growth"]
    + [pb.Arm("raea", "raea", pb.RAEAConfig(kappa=0.0))],
    ids=lambda a: a.name,
)
def test_expected_e_value_at_most_one_under_boundary_null(arm):
    """E[E_t] <= 1 at the boundary null for a fixed t (Monte Carlo, 3 standard errors)."""
    s = pb.generate_g1(
        pb.NULL_SCENARIOS["N2_benign_burst"], range(1, 801), pb.HARM_MEAN
    )
    r = pb.replay(s, arm, 0.10, alt_mean=pb.ALT_MEAN)
    e = np.exp(np.minimum(r.log_e_final, 50))
    assert e.mean() <= 1 + 3 * e.std(ddof=1) / np.sqrt(len(e)) + 1e-9
