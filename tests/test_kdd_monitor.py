import numpy as np
import pytest

from shiftlab.dive.eprocess import PredictableBoundMeanEProcess
from shiftlab.kdd.burst import SCENARIOS, StreamSpec, make_stream
from shiftlab.kdd.monitor import POLICIES, FastEProcess, run_monitor


def test_fast_eprocess_matches_reference():
    rng = np.random.default_rng(0)
    a, b = FastEProcess(), PredictableBoundMeanEProcess()
    for _ in range(300):
        q = rng.uniform(0.1, 1)
        bd = 5 / q + 0.1
        v = float(np.clip(rng.normal(0, 2), -bd, bd))
        assert abs(a.update(v, bound=bd) - b.update(v, bound=bd)) < 1e-9


@pytest.mark.parametrize("family", ["A", "B"])
def test_generator_excess_matches_target(family):
    for sc in SCENARIOS:
        st = make_stream(StreamSpec(sc, family=family, harm="strong"), 3)
        assert st.cost[~st.disagree].max(initial=0) == 0
        assert (st.onset is None) == (sc in ("stable_null", "benign_burst"))


@pytest.mark.parametrize("name", list(POLICIES))
@pytest.mark.parametrize("tariffs", ["unit", "variable"])
def test_hard_budget_never_violated(name, tariffs):
    for sc in ("harmful_burst", "benign_burst"):
        st = make_stream(StreamSpec(sc, n=800, n_val=200, harm="strong"), 5, tariffs)
        r = run_monitor(st, POLICIES[name](), 0.05, stop_at_alarm=False)
        assert r.spent <= r.budget + 1e-9


def test_policy_rate_is_past_only():
    # Flipping the current event's disagreement/cost must not change any q (predictability).
    st = make_stream(StreamSpec("harmful_burst", n=600, n_val=200), 7)
    a = run_monitor(st, POLICIES["paced_gate"](), 0.2, stop_at_alarm=False, record=True)
    k = 300
    st.disagree[k] = ~st.disagree[k]
    st.cost[k] = 5.0 if st.disagree[k] else 0.0
    b = run_monitor(st, POLICIES["paced_gate"](), 0.2, stop_at_alarm=False, record=True)
    assert np.array_equal(a.q[: k + 1], b.q[: k + 1])
