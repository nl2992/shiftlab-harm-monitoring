"""No-lookahead: decisions at t depend only on events before t (charter Section 3)."""

import numpy as np
import pytest

from shiftlab.dive import pathwise_budget as pb

ARMS = [
    a
    for a in pb.standard_arms(
        {"raea": pb.RAEAConfig(), "raea_reserve_only": pb.RAEAConfig(growth=False)}
    )
    if a.kind not in {"full_feedback", "oracle"}
]
CUT = 2000


def _streams():
    return pb.generate_g1(
        pb.G1_SCENARIOS["S3"], range(65000000, 65000003), pb.HARM_MEAN
    )


@pytest.mark.parametrize("arm", ARMS, ids=lambda a: a.name)
def test_future_perturbation_leaves_past_unchanged(arm):
    base, changed = _streams(), _streams()
    rng = np.random.default_rng(7)
    changed.disagreement[:, CUT:] = (
        rng.random(changed.disagreement[:, CUT:].shape) < 0.5
    )
    changed.cost[:, CUT:] = np.where(changed.disagreement[:, CUT:], 5.0, 0.0)
    changed.tariff[:, CUT:] = 2.5
    a = pb.replay(base, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    b = pb.replay(changed, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    np.testing.assert_array_equal(a.q_path[:, : CUT + 1], b.q_path[:, : CUT + 1])
    np.testing.assert_array_equal(a.bet_path[:, : CUT + 1], b.bet_path[:, : CUT + 1])
    np.testing.assert_array_equal(a.queried_path[:, :CUT], b.queried_path[:, :CUT])


@pytest.mark.parametrize("arm", ARMS, ids=lambda a: a.name)
def test_current_event_does_not_enter_its_own_decision(arm):
    """Changing A_t, C_t and D_t at t=CUT must not change q_t or the bet decision at CUT."""
    base, changed = _streams(), _streams()
    changed.disagreement[:, CUT] = ~changed.disagreement[:, CUT]
    changed.cost[:, CUT] = np.where(changed.disagreement[:, CUT], -5.0, 0.0)
    changed.tariff[:, CUT] = 0.5
    a = pb.replay(base, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    b = pb.replay(changed, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    np.testing.assert_array_equal(a.q_path[:, CUT], b.q_path[:, CUT])
    np.testing.assert_array_equal(a.bet_path[:, CUT], b.bet_path[:, CUT])


def test_cost_read_only_when_queried():
    """Unqueried disagreement costs never matter: replace them all and nothing changes."""
    base, changed = _streams(), _streams()
    arm = pb.Arm("r", "raea", pb.RAEAConfig())
    a = pb.replay(base, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    hidden = ~a.queried_path
    changed.cost = np.where(hidden & changed.disagreement, -changed.cost, changed.cost)
    b = pb.replay(changed, arm, 0.05, alt_mean=pb.ALT_MEAN, record_q=True)
    np.testing.assert_array_equal(a.first_alarm, b.first_alarm)
    np.testing.assert_array_equal(a.q_path, b.q_path)
