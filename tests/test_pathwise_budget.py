"""Fidelity of the vectorised Paper 3 replay to the registered implementations."""

import numpy as np
import pytest

from shiftlab.dive import pathwise_budget as pb
from shiftlab.dive.gated_monitor_comparison import replay_gated
from shiftlab.dive.query import (
    EvidenceDirectedQueryPolicy,
    ExactMixtureGrowthQueryPolicy,
)

SEEDS = range(65000000, 65000006)


@pytest.fixture(scope="module")
def s3():
    return pb.generate_g1(pb.G1_SCENARIOS["S3"], SEEDS, pb.HARM_MEAN)


@pytest.mark.parametrize(
    "registered,kind", [("gated_ht_fixed", "fixed"), ("gated_ht_paced", "paced")]
)
@pytest.mark.parametrize("budget", [0.02, 0.10])
def test_fixed_and_paced_match_replay_gated(s3, registered, kind, budget):
    mine = pb.replay(s3, pb.Arm(kind, kind), budget, alt_mean=pb.ALT_MEAN)
    for i in range(s3.n):
        ref = replay_gated(
            arm=registered,
            x=np.zeros((pb.T, 1)),
            paired_cost=s3.cost[i],
            disagreement=s3.disagreement[i],
            tariffs=s3.tariff[i],
            uniforms=s3.coin[i],
            validation_disagreement=s3.val_disagreement[i],
            validation_tariffs=s3.val_tariff[i],
            budget_rate=budget,
        )
        assert (
            ref.first_alarm if ref.first_alarm is not None else -1
        ) == mine.first_alarm[i]
        assert ref.dollars == pytest.approx(mine.dollars[i], abs=1e-9)
        assert ref.budget == pytest.approx(mine.budget[i])
        assert ref.log_e[-1] == pytest.approx(mine.log_e_final[i], abs=1e-9)
        assert int(ref.queried.sum()) == mine.labels[i]


def test_vector_evidence_directed_matches_class():
    rng = np.random.default_rng(0)
    for _ in range(200):
        q_min = rng.uniform(0.05, 0.5)
        policy = EvidenceDirectedQueryPolicy(q_min=q_min, q_max=1.0, alpha=pb.ALPHA)
        log_e, frac = rng.normal(0, 3), rng.uniform()
        expected = policy.propensity(log_e_value=log_e, remaining_fraction=frac)
        got = pb.evidence_directed_q(np.array([log_e]), np.array([frac]), q_min, 1.0)[0]
        assert got == pytest.approx(expected, abs=1e-12)


def test_vector_exact_growth_matches_class():
    policies, etas, p_up = [], np.array([0.1, 0.3, 0.5, 0.7]), np.full(4, 0.6)
    for q_fixed in (0.2, 0.4, 0.55, 1.0):
        q_min = max(0.05, q_fixed / 2)
        policy = ExactMixtureGrowthQueryPolicy(
            target_rate=q_fixed,
            q_min=q_min,
            q_max=1.0,
            bound=5 / q_min + 0.1,
            initial_stake=0.31,
        ).fit_multiplier(
            proxy=np.array([-0.1]),
            probability_positive=np.array([0.6]),
            contrast_zero=np.array([-5.1]),
            contrast_one=np.array([4.9]),
        )
        policies.append(policy)
    vector = pb._vector_exact_policy(policies)(etas, p_up)
    for i, policy in enumerate(policies):
        expected = policy.probabilities(
            proxy=np.array([-0.1]),
            probability_positive=np.array([0.6]),
            contrast_zero=np.array([-5.1]),
            contrast_one=np.array([4.9]),
            effective_stake=float(etas[i]),
        )[0]
        assert vector[i] == pytest.approx(expected, abs=1e-12)


def test_reproducible(s3):
    again = pb.generate_g1(pb.G1_SCENARIOS["S3"], SEEDS, pb.HARM_MEAN)
    for field in ("disagreement", "cost", "tariff", "coin"):
        np.testing.assert_array_equal(getattr(s3, field), getattr(again, field))
    arm = pb.standard_arms()[-3]
    first = pb.replay(s3, arm, 0.05, alt_mean=pb.ALT_MEAN)
    second = pb.replay(again, arm, 0.05, alt_mean=pb.ALT_MEAN)
    np.testing.assert_array_equal(first.first_alarm, second.first_alarm)
    np.testing.assert_array_equal(first.dollars, second.dollars)


def test_seed_tag_separates_generators():
    g1 = pb.generate_g1(pb.G1_SCENARIOS["S2"], [1], pb.HARM_MEAN)
    g2 = pb.generate_g2("S2", [1], pb.HARM_MEAN)
    assert not np.array_equal(g1.coin, g2.coin)


def test_growth_matches_direct_expectation():
    q, eta, r, p = 0.3, 0.4, 0.2, 0.7
    b = 5 / q + 0.1
    direct = (1 - r * q) * np.log(1 - eta * 0.1 / b) + r * q * (
        p * np.log(1 + eta * (-0.1 + 5 / q) / b)
        + (1 - p) * np.log(1 + eta * (-0.1 - 5 / q) / b)
    )
    assert pb.growth_per_event(q, eta, r, p) == pytest.approx(direct)
