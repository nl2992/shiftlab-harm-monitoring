"""Pathwise budget feasibility and reserve accounting (charter T2)."""

import numpy as np
import pytest

from shiftlab.dive import pathwise_budget as pb

ARMS = [
    a
    for a in pb.standard_arms(
        {"raea": pb.RAEAConfig(), "raea_reserve_only": pb.RAEAConfig(growth=False)}
    )
    if a.kind != "full_feedback"
]


@pytest.mark.parametrize("scenario", ["S3", "S7"])
@pytest.mark.parametrize("budget", [0.02, 0.20])
def test_no_overspend_any_arm(scenario, budget):
    s = pb.generate_g1(
        pb.G1_SCENARIOS[scenario], range(65000000, 65000008), pb.HARM_MEAN
    )
    for arm in ARMS:
        r = pb.replay(s, arm, budget, alt_mean=pb.ALT_MEAN, record_q=True)
        spend = np.cumsum(r.queried_path * s.tariff, axis=1)
        assert np.all(spend <= r.budget[:, None] + 1e-9), arm.name
        assert np.all(r.dollars <= r.budget + 1e-9)


def test_adversarial_tariffs_never_overspend():
    s = pb.generate_g1(pb.G1_SCENARIOS["S5"], range(65000000, 65000008), pb.HARM_MEAN)
    s.tariff[:] = pb.C_MAX  # every label at the maximum price
    s.disagreement[:, 1600:] = True
    for arm in ARMS:
        r = pb.replay(s, arm, 0.05, alt_mean=pb.ALT_MEAN)
        assert np.all(r.dollars <= r.budget + 1e-9), arm.name


def test_reserve_is_held_until_release():
    s = pb.generate_g1(pb.G1_SCENARIOS["S4"], range(65000000, 65000008), pb.HARM_MEAN)
    s.disagreement[:] = True  # spend as fast as possible
    config = pb.RAEAConfig(reserve=0.4, kappa=None, growth=False)
    r = pb.replay(
        s, pb.Arm("r", "raea", config), 0.05, alt_mean=pb.ALT_MEAN, record_q=True
    )
    spend = np.cumsum(r.queried_path * s.tariff, axis=1)
    half = pb.T // 2 - 1
    assert np.all(spend[:, half] <= 0.6 * r.budget + 1e-9)
    assert np.all(
        spend[:, half] >= 0.6 * r.budget - pb.C_MAX - 1e-9
    )  # active part is used
    # Before the 0.75 release, spending is capped at active + 1/3 reserve.
    assert np.all(spend[:, int(0.75 * pb.T) - 1] <= (0.6 + 0.4 / 3) * r.budget + 1e-9)
    assert np.all(r.dollars <= r.budget + 1e-9)


def test_early_release_opens_next_tranche_only():
    s = pb.generate_g1(pb.G1_SCENARIOS["S1"], range(65000000, 65000008), 5.0)
    s.disagreement[:] = True
    config = pb.RAEAConfig(
        reserve=0.4, kappa=0.0, growth=False
    )  # trigger whenever log E >= 0
    r = pb.replay(
        s, pb.Arm("r", "raea", config), 0.05, alt_mean=pb.ALT_MEAN, record_q=True
    )
    spend = np.cumsum(r.queried_path * s.tariff, axis=1)
    # Even with early release, before progress 0.5 at most one tranche (1/3 of reserve) opens.
    assert np.all(spend[:, pb.T // 2 - 1] <= (0.6 + 0.4 / 3) * r.budget + 1e-9)
