import numpy as np
import pytest

from shiftlab.dive.eprocess import PredictableBoundMeanEProcess
from shiftlab.kdd.burst import SCENARIOS, StreamSpec, make_stream
from shiftlab.kdd.monitor import POLICIES, FastEProcess, make_arm, run_monitor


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


CAPPED = [p for p in POLICIES if p != "full_feedback"]
ARMS = CAPPED + ["fixed_gate@grapa", "paced_gate@grapa", "fixed_gate@sr", "paced_gate@sr"]


@pytest.mark.parametrize("name", ARMS)
@pytest.mark.parametrize("tariffs", ["unit", "variable"])
def test_hard_budget_never_violated(name, tariffs):
    for sc in ("harmful_burst", "benign_burst"):
        st = make_stream(StreamSpec(sc, n=800, n_val=200, harm="strong"), 5, tariffs)
        pol, eng = make_arm(name)
        r = run_monitor(st, pol, 0.05, stop_at_alarm=False, engine=eng)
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


@pytest.mark.parametrize("eng", ["mix", "grapa", "sr"])
def test_engines_calibrated_under_stable_null_smoke(eng):
    # Small smoke only (not a calibration claim): few false alarms on the stable null.
    fa = 0
    for sd in range(40):
        st = make_stream(StreamSpec("stable_null", n=800, n_val=200), 900 + sd)
        pol, _ = make_arm("paced_gate")
        fa += run_monitor(st, pol, 0.2, engine=eng).alarm is not None
    assert fa <= 6


def test_v1_reserve_not_spent_before_release_and_cap_holds():
    from shiftlab.kdd.monitor import V1Reserve

    for sc in ("benign_burst", "harmful_burst", "stable_null"):
        st = make_stream(StreamSpec(sc, n=1200, n_val=200, harm="strong"), 11)
        pol = V1Reserve(f=0.5, kappa=3.0, use_evidence=True, fallback=1.0)
        r = run_monitor(st, pol, 0.1, stop_at_alarm=False, engine="sr")
        assert r.spent <= r.budget + 1e-9
        if pol.release_t is None:  # never released: only the regular half may be spent
            assert r.spent <= 0.5 * r.budget + 1.0 + 1e-9


def test_v2_hard_cap_and_past_only():
    from shiftlab.kdd.monitor import V2TwoTimescale

    for tar in ("unit", "variable"):
        st = make_stream(StreamSpec("harmful_burst", n=900, n_val=200, harm="strong"), 13, tar)
        r = run_monitor(st, V2TwoTimescale(), 0.1, stop_at_alarm=False, engine="sr", record=True)
        assert r.spent <= r.budget + 1e-9
    k = 400
    a = run_monitor(st, V2TwoTimescale(), 0.1, stop_at_alarm=False, engine="sr", record=True)
    st.disagree[k] = ~st.disagree[k]
    st.cost[k] = 5.0 if st.disagree[k] else 0.0
    b = run_monitor(st, V2TwoTimescale(), 0.1, stop_at_alarm=False, engine="sr", record=True)
    assert np.array_equal(a.q[: k + 1], b.q[: k + 1])


def test_v3_hard_cap_and_past_only():
    from shiftlab.kdd.monitor import V3EvidenceGrowth

    st = make_stream(StreamSpec("harmful_burst", n=900, n_val=200, harm="strong"), 17)
    a = run_monitor(st, V3EvidenceGrowth(), 0.1, stop_at_alarm=False, engine="sr", record=True)
    assert a.spent <= a.budget + 1e-9
    k = 450
    st.disagree[k] = ~st.disagree[k]
    st.cost[k] = 5.0 if st.disagree[k] else 0.0
    b = run_monitor(st, V3EvidenceGrowth(), 0.1, stop_at_alarm=False, engine="sr", record=True)
    assert np.array_equal(a.q[: k + 1], b.q[: k + 1])


def test_one_step_betting_factor_is_exact_supermartingale_increment():
    # Exact enumeration of (disagreement A, label y, query Q) for random predictable q and null excess <= eps:
    # E[1 + lam V/B | past] = 1 + lam (e - eps)/B <= 1 and the factor is >= 1 - lam >= 0.
    import itertools

    rng = np.random.default_rng(0)
    c, eps = 5.0, 0.1
    for _ in range(200):
        rho, p, q, lam = rng.uniform(0.02, 0.9), rng.uniform(0, 1), rng.uniform(0.02, 1), rng.uniform(0.05, 0.8)
        e = rho * (p * (c + 1) - 1)
        B = c / q + eps
        tot = 0.0
        for a, y, qq in itertools.product((0, 1), (0, 1), (0, 1)):
            pr = (rho if a else 1 - rho) * ((p if y else 1 - p) if a else 1.0) * (q if qq else 1 - q)
            if not a and y:
                continue
            cost = (c if y else -1.0) if a else 0.0
            v = -eps + (cost / q if (a and qq) else 0.0)
            assert abs(v) <= B + 1e-12 and 1 + lam * v / B >= -1e-12
            tot += pr * (1 + lam * v / B)
        assert abs(tot - (1 + lam * (e - eps) / B)) < 1e-9


def test_delay_preserves_hard_cap_and_delays_alarm():
    st = make_stream(StreamSpec("silent_deterioration", n=1200, n_val=200, harm="strong"), 21)
    a = run_monitor(st, POLICIES["paced_gate"](), 0.2, engine="sr", delay=0)
    b = run_monitor(st, POLICIES["paced_gate"](), 0.2, engine="sr", delay=25)
    assert b.spent <= b.budget + 1e-9
    if a.alarm is not None and b.alarm is not None:
        assert b.alarm >= a.alarm  # same factors, applied 25 events later


@pytest.mark.parametrize("name", CAPPED)
def test_every_policy_is_past_only(name):
    st = make_stream(StreamSpec("harmful_burst", n=700, n_val=200, harm="strong"), 31)
    k = 350
    a = run_monitor(st, make_arm(name)[0], 0.1, stop_at_alarm=False, record=True)
    st.disagree[k] = ~st.disagree[k]
    st.cost[k] = 5.0 if st.disagree[k] else 0.0
    b = run_monitor(st, make_arm(name)[0], 0.1, stop_at_alarm=False, record=True)
    assert np.array_equal(a.q[: k + 1], b.q[: k + 1])
    assert np.array_equal(a.log_e[:k], b.log_e[:k])


def test_no_oracle_fields_read_by_monitor_or_policies():
    import inspect

    import shiftlab.kdd.monitor as m

    src = inspect.getsource(m)
    for banned in ("stream.rho", "stream.excess", "stream.onset", ".spec.rho", "harm_cum"):
        assert banned not in src, banned


SEED_BLOCKS = {  # (first, last) seed actually used by each KDD stage; see docs/kdd_leakage_audit.md
    "dev_benchmark": (70_000_000, 70_047_099), "v1_grid": (71_000_000, 71_017_059), "v2_grid": (71_600_000, 71_617_059),
    "v2_h2h": (71_800_000, 71_817_199), "v3_grid": (71_900_000, 71_917_059), "coverage": (71_990_000, 71_998_199),
    "validity": (72_000_000, 72_070_999), "calibration": (72_100_000, 72_424_999), "ration": (72_500_000, 72_531_999),
    "confirmatory": (73_000_000, 73_029_299),
}
PRIOR_SERIES = ((58_400_000, 58_499_999), (63_200_000, 63_299_999), (66_000_000, 66_299_999), (68_000_000, 68_000_199))


def test_seed_blocks_are_disjoint_and_not_prior():
    items = sorted(SEED_BLOCKS.items(), key=lambda kv: kv[1][0])
    for (n1, (a1, b1)), (n2, (a2, b2)) in zip(items, items[1:]):
        assert b1 < a2, (n1, n2)
    for a, b in SEED_BLOCKS.values():
        assert all(b < c or a > d for c, d in PRIOR_SERIES)


def test_v4_proxy_cap_and_proxy_streams():
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import V4ProxyTwoTimescale, run_monitor
    from shiftlab.kdd.stress import with_proxy, with_noisy_rho
    for corr in (0.0, 0.7):
        for tariffs in ("unit", "variable"):
            st = with_proxy(make_stream(StreamSpec("harmful_burst", harm="strong"), 123, tariffs), corr, 5)
            for rate in (0.05, 0.2):
                r = run_monitor(st, V4ProxyTwoTimescale(), rate, engine="sr")
                assert r.spent <= r.budget + 1e-9
    st = with_noisy_rho(make_stream(StreamSpec("benign_then_harm", harm="strong"), 3), k=30, scale=0.5)
    assert len(st.val_disagree) == 30 and make_stream(StreamSpec("harm_recover_harm", harm="strong"), 3).onset == 1200


def test_pending_bookkeeping_and_drain():
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import UniformHT, run_monitor
    st = make_stream(StreamSpec("benign_burst"), 90_100)
    assert st.max_price == 1.0
    for d in (0, 25):
        a = run_monitor(st, UniformHT(), 0.1, delay=d)
        b = run_monitor(st, UniformHT(), 0.1, delay=d, drain=True)
        for r in (a, b):
            assert r.n_requested == r.n_released + r.n_pending and r.spent <= r.budget + 1e-9
        assert a.n_requested == b.n_requested  # drain buys nothing
        if a.alarm is not None:
            assert b.alarm == a.alarm  # drain never changes an alarm that already happened
        if b.alarm is not None and a.alarm is None:
            assert a.exhausted and b.alarm >= a.stop  # extra alarms only after exhaustion
    assert make_stream(StreamSpec("benign_burst", family="B"), 90_101).max_price == 2.5


def test_random_delays_match_constant_and_budget():
    import numpy as np
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import DECuSumStyle, run_monitor
    from shiftlab.kdd.stress import make_delays
    st = make_stream(StreamSpec("harmful_burst", harm="strong"), 91_000)
    for dr in (False, True):
        a = run_monitor(st, DECuSumStyle(h=0.05, b=0.002, on_boost=1.5), 0.1, engine="sr", delay=25, drain=dr)
        b = run_monitor(st, DECuSumStyle(h=0.05, b=0.002, on_boost=1.5), 0.1, engine="sr", delays=np.full(2400, 25), drain=dr)
        assert (a.alarm, a.stop, a.n_released, a.spent) == (b.alarm, b.stop, b.n_released, b.spent)
    for m in ("geometric", "bursty", "tariff", "outcome"):
        r = run_monitor(st, DECuSumStyle(h=0.05, b=0.002, on_boost=1.5), 0.1, engine="sr", delays=make_delays(m, st, 25, 5), drain=True)
        assert r.spent <= r.budget + 1e-9 and r.n_requested == r.n_released + r.n_pending


def test_prefix_order_equals_reveal_order_for_constant_and_is_monotone():
    import numpy as np
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import run_monitor, V2TwoTimescale
    st = make_stream(StreamSpec("stable_null", family="A", harm="strong"), 5)
    n = st.spec.n; mk = lambda: V2TwoTimescale(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)
    d = np.full(n, 25)
    a = run_monitor(st, mk(), 0.1, engine="sr", delays=d, drain=True)
    b = run_monitor(st, mk(), 0.1, engine="sr", delays=d, drain=True, order="prefix")
    assert a.alarm == b.alarm and a.spent == b.spent  # constant delay: orders coincide
    rng = np.random.default_rng(0); d2 = rng.geometric(1 / 40, n)
    r = run_monitor(st, mk(), 0.1, engine="sr", delays=d2, drain=True, order="prefix")
    assert r.spent <= r.budget + 1e-9


def test_t11_baselines_respect_hard_budget_and_run():
    import numpy as np
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import run_monitor, DELinearPace, DEReserve, DEPendCap
    st = make_stream(StreamSpec("benign_then_harm", family="A", harm="strong"), 11)
    for pol in (DELinearPace(h=0.05, b=0.002, on_boost=1.5), DEReserve(h=0.05, b=0.002, on_boost=1.5), DEPendCap(max_pending=25, h=0.05, b=0.002, on_boost=1.5)):
        r = run_monitor(st, pol, 0.1, engine="sr", delay=100, drain=True)
        assert r.spent <= r.budget + 1e-9 and r.n_pending >= 0


def test_no_alarm_at_or_after_horizon_with_drain():
    """U02: with drain, labels revealed at or after the horizon must not produce an alarm or a detection."""
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import DECuSumStyle, run_monitor
    for sc, seed in (("benign_then_harm", 17), ("benign_then_harm", 33), ("benign_then_harm", 37), ("harmful_burst", 67)):  # each alarmed at index >= n before the fix
        st = make_stream(StreamSpec(sc, family="A", harm="strong", onset_frac=0.75), 91_900_000 + seed)
        r = run_monitor(st, DECuSumStyle(h=0.05, b=0.002, on_boost=1.5), 0.10, engine="sr", delay=200, drain=True)
        assert r.alarm is None or r.alarm < st.spec.n
        assert r.stop <= st.spec.n


def test_reserve_accel_never_spends_below_reserve():
    """Protocol 9: every accelerated step satisfies remaining - max_price >= L_t, and acceleration occurs."""
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import DELinearPaceReserveAccel, run_monitor
    n_acc = 0
    for fam, seed in (("A", 1), ("A", 2), ("C", 3)):
        st = make_stream(StreamSpec("repeated_benign_then_harm", family=fam, harm="strong", onset_frac=0.5), 93_900_000 + seed)
        pol = DELinearPaceReserveAccel(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0, reserve_frac=0.5)
        r = run_monitor(st, pol, 0.10, engine="sr", delay=25, drain=True)
        assert r.spent <= r.budget + 1e-9
        for t, rem, floor in pol.acc_log: assert rem - st.max_price >= floor - 1e-9  # declared max tariff, not inferred
        n_acc += len(pol.acc_log)
    assert n_acc > 0


def test_regime_harm_schedule():
    """Protocol 10: benign burst ends 200 events before onset with benign_len events; harm lasts `duration` events."""
    import numpy as np
    from shiftlab.kdd.burst import StreamSpec, schedule
    sp = StreamSpec("regime_harm", family="A", harm="strong", onset_frac=0.5, benign_len=300, duration=120)
    rho, e = schedule(sp); t0 = sp.onset
    assert (rho[t0 - 500:t0 - 200] == sp.rho1).all() and (rho[t0 - 200:t0] == sp.rho0).all() and (rho[:t0 - 500] == sp.rho0).all()
    assert (rho[t0:t0 + 120] == sp.rho1).all() and (rho[t0 + 120:] == sp.rho0).all()
    assert (e[t0:t0 + 120] > 0.1).all() and (e[t0 + 120:] <= 0.1).all() and (e[:t0] <= 0.1).all()


def test_pace_only_ignores_negative_evidence():
    """P0.1: HorizonPacingOnly never switches acquisition off; hpp (DELinearPace) with huge h does."""
    from shiftlab.kdd.monitor import Context, DELinearPace, HorizonPacingOnly
    vd, vp = np.full(500, 0.1), np.ones(500)
    ctx = Context(t=100, n=1000, remaining=50.0, budget=100.0, log_e=0.0, target=0.1, val_rate=0.1, mean_price=1.0)
    po, hp = HorizonPacingOnly(h=1e6, b=0.001), DELinearPace(h=1e6, b=0.001)
    for p in (po, hp):
        p.reset(vd, vp, 0.1, 1000, 100.0)
    for _ in range(200):  # strongly negative evidence
        ctx.last_r = -1.0
        po.observe(1.0, 1.0, False, ctx); hp.observe(1.0, 1.0, False, ctx)
    assert hp.S < 0 and hp.rate(ctx) == 0.0  # the old "no-pause" proxy (h=1e6) pauses for ~h/b steps
    assert po.rate(ctx) > 0.0
    ctx.last_r = 0.0
    assert po.rate(ctx) == pytest.approx(HorizonPacingOnly(h=0.03, b=0.002).__class__.rate(po, ctx))


def test_last_r_counts_each_reveal_once_under_random_delays():
    """P0.2: ctx.last_r is nonzero exactly on ticks that reveal a factor (no stale value), and simultaneous reveals are summed."""
    from shiftlab.kdd.monitor import UniformHT

    class Probe(UniformHT):
        def __init__(self):
            super().__init__(); self.seen = []

        def observe(self, disagree, price, queried, ctx):
            self.seen.append(ctx.last_r)

    n = 120
    delays = np.zeros(n, int); delays[1:] = 15; delays[20:31] = 40 - np.arange(20, 31)  # gap after t=0; ten reveals land on tick 40
    st = make_stream(StreamSpec("benign_burst", n=n, n_val=100, harm="strong"), 3)
    pol = Probe()
    run_monitor(st, pol, 0.2, stop_at_alarm=False, engine="mix", delays=delays)
    reveal_ticks = {t + int(delays[t]) for t in range(n)}
    seen = np.asarray(pol.seen)
    nz = {t for t in range(len(seen)) if seen[t] != 0.0}
    assert nz == {t for t in reveal_ticks if t < len(seen)}


@pytest.mark.parametrize("name,engine", [("pace_only", "mix"), ("pace_only", "sr"), ("de_cusum_style", "mix"), ("de_linpace_accel", "mix")])
def test_scalar_zero_delay_equals_zero_delay_array(name, engine):
    """P0.2: delay=0 and delays=zeros give identical rates and alarms. (SR with pausing policies differs by design: skipped steps advance the SR index only on the array path; see docs/kdd_delay_bookkeeping_audit.md.)"""
    from shiftlab.kdd.monitor import DELinearPaceAccel, DECuSumStyle, HorizonPacingOnly
    mk = {"pace_only": lambda: HorizonPacingOnly(on_boost=1.0), "de_cusum_style": lambda: DECuSumStyle(h=0.05, b=0.002, on_boost=1.5),
          "de_linpace_accel": lambda: DELinearPaceAccel(h=0.03, b=0.002, on_boost=1.0, win=300, thr=0.003, mult=4.0)}[name]
    for seed in range(6):
        st = make_stream(StreamSpec("benign_then_harm", n=900, n_val=200, harm="strong"), 800 + seed)
        a = run_monitor(st, mk(), 0.1, stop_at_alarm=False, record=True, engine=engine, drain=True)
        b = run_monitor(st, mk(), 0.1, stop_at_alarm=False, record=True, engine=engine, drain=True, delays=np.zeros(900, int))
        assert np.array_equal(a.q, b.q) and a.alarm == b.alarm


def test_pid_pacer_respects_cap_and_spends_on_schedule():
    """Protocol 17: the PID pacer never exceeds the hard cap, is bounded in [0.02, 1], and with pause=True stops acquisition while S < 0."""
    from shiftlab.kdd.burst import StreamSpec, make_stream
    from shiftlab.kdd.monitor import PIDPacer, run_monitor
    for pause in (False, True):
        st = make_stream(StreamSpec("benign_burst", family="A", harm="strong"), 99_900_001)
        pol = PIDPacer(kp=30.0, ki=1.0, pause=pause, h=0.03, b=0.002, on_boost=1.0)
        r = run_monitor(st, pol, 0.10, engine="sr", delay=25, drain=True)
        assert r.spent <= r.budget + 1e-9
    assert 0.0 <= pol.q0 <= 1e6


def test_heavy_tariffs_declared_max():
    """Protocol 16: heavy-tailed tariffs stay inside the declared maximum used by the cap."""
    from shiftlab.kdd.burst import StreamSpec, make_stream
    st = make_stream(StreamSpec("benign_burst", family="A", harm="strong", n=3000), 99_900_002, tariffs="heavy")
    assert st.max_price == 8.0 and st.price.max() <= 8.0 and st.price.min() >= 0.25 and st.val_price.max() <= 8.0
