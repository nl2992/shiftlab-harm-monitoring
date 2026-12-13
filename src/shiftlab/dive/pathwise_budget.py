"""Paper 3: allocating a hard label-dollar budget over time for gated paired-harm monitoring.

Every stream is simulated with common random numbers, and every arm is replayed with the same
betting engine, query coins and pathwise guard. Replay is vectorised over streams and loops
over time, so each arm's decision at event ``t`` can only read arrays indexed ``< t``, plus the
public schedule of the horizon.

Information rule (see ``docs/pathwise_harm_budget/charter.md``, Section 3): the query
propensity ``q_t``, the support bound ``5/q_t + eps``, the stake mixture and the budget guard
are functions of ``F_{t-1}`` only. The current disagreement flag ``A_t``, tariff ``C_t`` and
cost ``D_t`` never enter them. A tariff-dependent or disagreement-dependent propensity would
need a null conditional on the current context, which this study does not assume.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

import numpy as np
from scipy.special import logsumexp

from .query import ExactMixtureGrowthQueryPolicy

PAPER3_TAG = (
    3_032_026  # mixed into every seed so streams never coincide with earlier papers'
)
M = 5.0  # |D_t| <= M
EPSILON = 0.1
ALPHA = 0.05
C_MIN, C_MAX = 0.5, 2.5
T = 3200
VALIDATION = 400
WINDOW = 200
R_BASE, R_BURST = 0.09, 0.42
STAKES = np.array([0.05, 0.1, 0.2, 0.4, 0.8])
Q_GRID = np.array([0.05, 0.10, 0.20, 0.40, 0.80, 1.00])
BUDGETS = (0.02, 0.05, 0.10, 0.20)
RELEASE_SCHEDULE = ((0.50, 1 / 3), (0.75, 2 / 3), (0.90, 1.0))
LOG_THRESHOLD = float(np.log(1 / ALPHA))

# ----------------------------------------------------------------------------------------------
# Streams


@dataclass(frozen=True)
class Scenario:
    name: str
    burst: tuple[int, int] | None  # [start, end) of r = R_BURST, monitor-time indices
    onset: int | None  # first harmful event, monitor-time index
    tariff_shift: int | None = None  # tariffs move from [0.5,1.5] to [1.5,2.5] here
    variance_shift: int | None = (
        None  # costs move from {-5,+5} to {-1,+1} here (null only)
    )
    boundary_null: bool = False  # E[D_t] = eps exactly on every event (hardest null)


G1_SCENARIOS = {
    "S1": Scenario("S1", None, 800),
    "S2": Scenario("S2", None, 2400),
    "S3": Scenario("S3", (1600, T), 2400),
    "S4": Scenario("S4", (1600, T), None),
    "S5": Scenario("S5", (1600, T), 1600),
    "S6": Scenario("S6", (1600, 2400), 2400),
    "S7": Scenario("S7", None, 2400, tariff_shift=1600),
}
MISALIGNED_SCENARIOS = {  # charter A3: onsets away from the release edges
    "S3_early": Scenario("S3_early", (1600, T), 2000),
    "S3_late": Scenario("S3_late", (1600, T), 2800),
}
NULL_SCENARIOS = {
    "N1_stationary": Scenario("N1_stationary", None, None, boundary_null=True),
    "N2_benign_burst": Scenario("N2_benign_burst", (1600, T), None, boundary_null=True),
    "N3_tariff_change": Scenario(
        "N3_tariff_change", None, None, 1600, boundary_null=True
    ),
    "N4_variance_change": Scenario(
        "N4_variance_change", (1600, T), None, None, 1600, True
    ),
}


@dataclass
class Streams:
    """Event arrays of shape (n_streams, T); validation arrays of shape (n_streams, V)."""

    disagreement: np.ndarray
    cost: np.ndarray  # D_t, zero on agreements
    tariff: np.ndarray
    coin: np.ndarray  # query uniforms shared by all arms
    expected: np.ndarray  # E[D_t | F_{t-1}], evaluator only
    rate: np.ndarray  # r_t schedule, evaluator and oracle only
    onset: np.ndarray  # per-stream onset, -1 for none
    val_disagreement: np.ndarray
    val_tariff: np.ndarray
    seeds: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=int))

    @property
    def n(self) -> int:
        return self.disagreement.shape[0]


def _rng(generator: str, seed: int) -> np.random.Generator:
    return np.random.default_rng([PAPER3_TAG, {"G1": 1, "G2": 2}[generator], int(seed)])


def _cost_mean_on_disagreement(expected: np.ndarray, rate: np.ndarray) -> np.ndarray:
    mean = np.divide(expected, rate, out=np.zeros_like(expected), where=rate > 0)
    if np.any(np.abs(mean) > M + 1e-12):
        raise ValueError(
            "harm intensity needs a mean beyond the cost bound at this rate"
        )
    return mean


def generate_g1(scenario: Scenario, seeds, harm_mean: float) -> Streams:
    """Primary generator: deterministic rate schedule, two-point costs, i.i.d. tariffs.

    ``harm_mean`` is the mean of ``D_t`` on a disagreement after onset (the deployed policy is
    wrong more often than the reference when they differ), so the per-event mean is
    ``r_t * harm_mean``. Before onset, and in harm-free scenarios, disagreements are balanced
    (``E[D_t] = 0``). Boundary nulls set ``E[D_t] = eps`` on every event.
    """
    seeds = np.asarray(list(seeds), dtype=int)
    n = len(seeds)
    rate = np.full(T, R_BASE)
    if scenario.burst is not None:
        rate[scenario.burst[0] : scenario.burst[1]] = R_BURST
    expected = np.zeros(T)
    if scenario.boundary_null:
        expected[:] = EPSILON
    if scenario.onset is not None:
        expected[scenario.onset :] = rate[scenario.onset :] * harm_mean
    mean = _cost_mean_on_disagreement(expected, rate)
    out = {k: np.empty((n, T)) for k in ("a", "c", "v", "u")}
    val_a, val_c = np.empty((n, VALIDATION)), np.empty((n, VALIDATION))
    for i, seed in enumerate(seeds):
        rng = _rng("G1", seed)
        val_a[i] = rng.random(VALIDATION) < R_BASE
        val_c[i] = 0.5 + rng.beta(2, 2, VALIDATION)
        out["a"][i] = rng.random(T)
        out["v"][i] = rng.random(T)
        out["c"][i] = rng.beta(2, 2, T)
        out["u"][i] = rng.random(T)
    active = out["a"] < rate
    scale = np.full(T, M)
    if scenario.variance_shift is not None:
        scale[scenario.variance_shift :] = 1.0
        # Same conditional mean with a smaller range: keep E[D | A] = mean (clipped to scale).
        if np.any(np.abs(mean[scenario.variance_shift :]) > 1.0 + 1e-12):
            raise ValueError("variance-change null needs |mean| <= 1 after the shift")
    p_up = (1 + mean / scale) / 2
    cost = np.where(active, np.where(out["v"] < p_up, scale, -scale), 0.0)
    low = np.full(T, 0.5)
    if scenario.tariff_shift is not None:
        low[scenario.tariff_shift :] = 1.5
    tariff = low + out["c"]
    onset = scenario.onset if scenario.onset is not None else -1
    return Streams(
        active,
        cost,
        tariff,
        out["u"],
        np.broadcast_to(expected, (n, T)).copy(),
        np.broadcast_to(rate, (n, T)).copy(),
        np.full(n, onset),
        val_a.astype(bool),
        val_c,
        seeds,
    )


G2_SCENARIOS = ("S1", "S2", "S3", "S4", "N2_benign_burst", "S3_wide")


def generate_g2(name: str, seeds, harm_mean: float) -> Streams:
    """Second generator: random burst timing and length, continuous costs, AR(1) tariffs.

    Bursts start uniformly in [0.4T, 0.6T) and last at least to 0.7T; harm (when present)
    starts uniformly in [0.7T, 0.8T). Costs on disagreements are ``M (2 Beta - 1)`` with the
    required conditional mean and Beta concentration 2. Tariffs follow a clipped AR(1) around
    1.5 that is independent of costs. ``N2_benign_burst`` is the boundary null.
    """
    if name not in G2_SCENARIOS:
        raise ValueError("unknown G2 scenario")
    seeds = np.asarray(list(seeds), dtype=int)
    n = len(seeds)
    rate = np.full((n, T), R_BASE)
    expected = np.zeros((n, T))
    onset = np.full(n, -1)
    active = np.empty((n, T), dtype=bool)
    cost = np.empty((n, T))
    tariff = np.empty((n, T))
    coin = np.empty((n, T))
    val_a, val_c = np.empty((n, VALIDATION), dtype=bool), np.empty((n, VALIDATION))
    for i, seed in enumerate(seeds):
        rng = _rng("G2", seed)
        start = int(rng.integers(int(0.4 * T), int(0.6 * T)))
        end = int(rng.integers(int(0.7 * T), T + 1))
        harm = int(rng.integers(int(0.7 * T), int(0.8 * T)))
        if name == "S3_wide":
            harm = int(rng.integers(int(0.55 * T), int(0.95 * T)))
        if name in {"S3", "S4", "N2_benign_burst", "S3_wide"}:
            rate[i, start:end] = R_BURST
        if name == "N2_benign_burst":
            expected[i] = EPSILON
        if name == "S1":
            harm = int(rng.integers(int(0.2 * T), int(0.3 * T)))
        if name in {"S1", "S2", "S3", "S3_wide"}:
            expected[i, harm:] = rate[i, harm:] * harm_mean
            onset[i] = harm
        mean = _cost_mean_on_disagreement(expected[i], rate[i])
        m = (1 + mean / M) / 2
        a_param, b_param = np.maximum(2 * m, 1e-9), np.maximum(2 * (1 - m), 1e-9)
        val_a[i] = rng.random(VALIDATION) < R_BASE
        noise = rng.normal(0, 0.15, VALIDATION + T)
        series = np.empty(VALIDATION + T)
        level = 1.5
        for k in range(VALIDATION + T):
            level = 1.5 + 0.97 * (level - 1.5) + noise[k]
            series[k] = level
        series = np.clip(series, C_MIN, C_MAX)
        val_c[i] = series[:VALIDATION]
        tariff[i] = series[VALIDATION:]
        active[i] = rng.random(T) < rate[i]
        cost[i] = np.where(active[i], M * (2 * rng.beta(a_param, b_param) - 1), 0.0)
        coin[i] = rng.random(T)
    return Streams(
        active, cost, tariff, coin, expected, rate, onset, val_a, val_c, seeds
    )


# ----------------------------------------------------------------------------------------------
# Allocation arms. Each returns (q, allow) from predictable state; allow=False skips the event.


def growth_per_event(q, eta, rate, p_up, epsilon=EPSILON):
    """Expected one-step log growth of a gated HT bet with predictable bound ``5/q + eps``.

    Two-point alternative: on a disagreement ``D = +5`` with probability ``p_up``, else -5.
    Arrays broadcast; ``q`` may carry a trailing grid axis.
    """
    q = np.asarray(q, dtype=float)
    bound = M / q + epsilon
    miss = np.log1p(-eta * epsilon / bound)
    up = np.log1p(eta * (-epsilon + M / q) / bound)
    down = np.log1p(eta * (-epsilon - M / q) / bound)
    hit = p_up * up + (1 - p_up) * down
    return (1 - rate * q) * miss + rate * q * hit


@dataclass(frozen=True)
class RAEAConfig:
    reserve: float = 0.30  # beta
    kappa: float | None = (
        0.50  # early release when log E >= kappa log(1/alpha); None = off
    )
    growth: bool = (
        True  # False: fixed q inside the released budget (reserve-only ablation)
    )
    dual_step: float = 10.0  # eta_lambda, in units of lambda_0 per unit of B overspend


STARTS = tuple(
    range(0, T, 400)
)  # started-mixture engine: fixed, equally weighted starts
HARM_MEAN = 2.0  # frozen from the pilot rule in the charter
ALT_MEAN = 1.5  # frozen alternative for growth-based allocation (charter amendment A1)
INCUMBENT_KINDS = ("fixed", "paced", "evidence_directed", "exact_growth", "de_onoff")
ENGINES = ("plain", "started")


@dataclass
class Arm:
    name: str
    kind: str
    raea: RAEAConfig | None = None
    engine: str = (
        "plain"  # "plain": one process from event 0; "started": mixture over STARTS
    )


def standard_arms(raea_configs: dict[str, RAEAConfig] | None = None) -> list[Arm]:
    """Every allocation rule with both engines, plus the two references."""
    arms = [Arm(f"{k}__{e}", k, engine=e) for k in INCUMBENT_KINDS for e in ENGINES]
    for name, config in (raea_configs or {"raea": RAEAConfig()}).items():
        arms += [Arm(f"{name}__{e}", "raea", config, e) for e in ENGINES]
    arms += [
        Arm("oracle", "oracle"),
        Arm("full_feedback__started", "full_feedback", engine="started"),
    ]
    return arms


@dataclass
class ReplayResult:
    first_alarm: np.ndarray  # -1 when none
    labels: np.ndarray
    dollars: np.ndarray
    exhausted_at: np.ndarray  # first event with B - S < C_MAX; T when never
    q_mean_post_onset: np.ndarray
    log_e_final: np.ndarray
    budget: np.ndarray
    dollars_at_alarm: np.ndarray | None = (
        None  # spend up to and including the alarm event
    )
    q_path: np.ndarray | None = None  # (n, T) when record_q
    queried_path: np.ndarray | None = None
    bet_path: np.ndarray | None = None


class _Mixture:
    """Vectorised ``PredictableBoundMeanEProcess`` (uniform weights over ``STAKES``)."""

    def __init__(self, n: int, starts: tuple[int, ...] = (0,)):
        self.starts = np.asarray(starts)
        self.log_wealth = np.zeros((n, len(starts), len(STAKES)))
        self.log_weight = -np.log(len(starts) * len(STAKES))

    def log_e(self, t: int) -> np.ndarray:
        live = (self.starts <= t)[None, :, None]
        logs = np.where(live, self.log_wealth, 0.0)
        return logsumexp(logs + self.log_weight, axis=(1, 2))

    def stake(self, t: int) -> np.ndarray:
        """Posterior mean stake of the live components (predictable)."""
        live = (self.starts <= t)[None, :, None]
        logs = np.where(live, self.log_wealth, -np.inf) + self.log_weight
        post = np.exp(logs - logsumexp(logs, axis=(1, 2), keepdims=True))
        return np.sum(post * STAKES[None, None, :], axis=(1, 2))

    def update(
        self, t: int, value: np.ndarray, bound: np.ndarray, bet: np.ndarray
    ) -> None:
        if np.any(bet & (np.abs(value) > bound * (1 + 1e-12))):
            raise ValueError("increment exceeds its predictable support bound")
        factors = np.log1p(STAKES[None, :] * (value / bound)[:, None])
        live = (self.starts <= t)[None, :, None]
        self.log_wealth += np.where(live & bet[:, None, None], factors[:, None, :], 0.0)


def evidence_directed_q(log_e, remaining_fraction, q_min, q_max):
    """Vectorised ``EvidenceDirectedQueryPolicy.propensity`` with its registered defaults."""
    urgency = np.clip(log_e / LOG_THRESHOLD, 0.0, 1.0)
    return q_min + (q_max - q_min) * urgency * remaining_fraction


def _vector_exact_policy(policies: list[ExactMixtureGrowthQueryPolicy]):
    """Solve every stream's ``ExactMixtureGrowthQueryPolicy`` in one call.

    The per-stream policies are fitted individually; the solver is the class's own bisection
    with its scalar attributes replaced by per-stream arrays (they broadcast unchanged).
    """
    vector = copy.copy(policies[0])
    vector.q_min = np.array([p.q_min for p in policies])
    vector.q_max = 1.0
    vector.bound = np.array([p.bound for p in policies])
    duals = np.array([p.dual for p in policies])
    costs = np.ones(len(policies))
    h = np.full(len(policies), -EPSILON)
    z0 = np.full(len(policies), -M - EPSILON)
    z1 = np.full(len(policies), M - EPSILON)

    def solve(eta: np.ndarray, p_up: np.ndarray) -> np.ndarray:
        return vector._solve_q(duals, h, p_up, z0, z1, costs, eta)

    return solve


def _fixed_q(val_a: np.ndarray, val_c: np.ndarray, budget_rate: float) -> np.ndarray:
    """``DisagreementPacer.fixed``: validation-matched constant rate, per stream."""
    target = budget_rate * val_c.mean(axis=1)
    spend = np.maximum((val_a * val_c).mean(axis=1), 1e-6)
    return np.minimum(1.0, target / spend)


def replay(
    streams: Streams,
    arm: Arm,
    budget_rate: float,
    *,
    alt_mean: float,
    record_q: bool = False,
) -> ReplayResult:
    """Replay one arm on all streams. ``alt_mean`` is the frozen alternative mean of ``D`` on a
    disagreement used by the growth-based arms; it is fixed before any comparison."""
    n = streams.n
    horizon = streams.disagreement.shape[1]  # T for the generators; any length for real paths
    val_a, val_c = streams.val_disagreement, streams.val_tariff
    c_bar = val_c.mean(axis=1)
    budget = (
        budget_rate * c_bar * horizon
    )  # B, as in replay_gated: pacer.target * len(events)
    q_fixed = _fixed_q(val_a, val_c, budget_rate)
    r_val = val_a.mean(axis=1)
    # Past-only window of A*C (pacer) and A (rate estimate), seeded from validation.
    window_ac = (val_a * val_c)[:, -WINDOW:].astype(float).copy()
    window_a = val_a[:, -WINDOW:].astype(float).copy()
    sum_ac, sum_a = window_ac.sum(axis=1), window_a.sum(axis=1)
    pacer_target = budget_rate * c_bar

    if arm.engine not in ENGINES:
        raise ValueError("unknown engine")
    process = _Mixture(n, tuple(range(0, horizon, 400)) if arm.engine == "started" else (0,))
    spent = np.zeros(n)
    labels = np.zeros(n, dtype=int)
    first_alarm = np.full(n, -1)
    exhausted_at = np.full(n, horizon)
    stopped = np.zeros(n, dtype=bool)
    q_post_sum = np.zeros(n)
    q_post_count = np.zeros(n)
    dollars_at_alarm = np.full(n, np.nan)
    q_path = np.zeros((n, horizon)) if record_q else None
    queried_path = np.zeros((n, horizon), dtype=bool) if record_q else None
    bet_path = np.zeros((n, horizon), dtype=bool) if record_q else None

    # Arm-specific predictable state
    p_alt = None
    if arm.kind in {"exact_growth", "raea"}:
        p_alt = np.full(n, (1 + alt_mean / M) / 2)
    if arm.kind == "evidence_directed":
        # Registered defaults (activation 0, power 1, taper 1); vectorised in _evidence_directed.
        ed_min = np.maximum(0.05, q_fixed / 2)
    if arm.kind == "exact_growth":
        q_min = np.maximum(0.05, q_fixed / 2)
        exact = []
        for i in range(n):
            target = float(np.clip(q_fixed[i], q_min[i], 1.0))
            policy = ExactMixtureGrowthQueryPolicy(
                target_rate=target,
                q_min=float(q_min[i]),
                q_max=1.0,
                bound=M / q_min[i] + EPSILON,
                initial_stake=float(STAKES.mean()),
            ).fit_multiplier(
                proxy=np.array([-EPSILON]),
                probability_positive=np.array([p_alt[i]]),
                contrast_zero=np.array([-M - EPSILON]),
                contrast_one=np.array([M - EPSILON]),
            )
            exact.append(policy)
        exact_vector = _vector_exact_policy(exact)
    if arm.kind == "oracle":
        onset = streams.onset
        post = np.where(
            np.arange(horizon)[None, :] >= np.where(onset < 0, horizon, onset)[:, None], 1.0, 0.0
        )
        need = (streams.rate * post * c_bar[:, None]).sum(axis=1)
        q_oracle = np.where(
            need > 0, np.minimum(1.0, budget / np.maximum(need, 1e-9)), 1.0
        )
        process = _Mixture(n, (0,))
    if arm.kind == "raea":
        cfg = arm.raea
        lam = np.zeros(n)
        released_level = np.zeros(n)  # fraction of the reserve released
        compensator = np.zeros(n)
        # lambda_0: smallest price at which the validation argmax rate is <= q_fixed.
        g0 = growth_per_event(
            Q_GRID[None, :], STAKES.mean(), r_val[:, None], p_alt[:, None]
        )  # (n, grid)
        marginal = r_val[:, None] * c_bar[:, None] * Q_GRID[None, :]
        candidates = np.geomspace(1e-6, 1e3, 400)
        lam0 = np.full(n, candidates[-1])
        for value in candidates[::-1]:
            choice = Q_GRID[np.argmax(g0 - value * marginal, axis=1)]
            lam0 = np.where(choice <= q_fixed + 1e-12, value, lam0)
        lam = lam0.copy()

    for t in range(horizon):
        # ---- predictable decisions (use only arrays from events < t) ----
        log_e_prev = process.log_e(t)
        remaining = budget - spent
        allow = (~stopped) & (remaining + 1e-12 >= C_MAX)
        if arm.kind == "full_feedback":
            allow = np.ones(
                n, dtype=bool
            )  # reference only: labels everything, no budget
        newly = (~stopped) & ~allow
        exhausted_at = np.where(newly, t, exhausted_at)
        stopped |= newly
        if arm.kind == "fixed":
            q = q_fixed.copy()
        elif arm.kind == "paced":
            q = np.clip(pacer_target / np.maximum(sum_ac / WINDOW, 1e-6), 0.10, 1.0)
        elif arm.kind == "evidence_directed":
            q = evidence_directed_q(
                log_e_prev, np.clip(remaining / budget, 0, 1), ed_min, 1.0
            )
        elif arm.kind == "exact_growth":
            q = exact_vector(process.stake(t), p_alt)
        elif arm.kind == "de_onoff":
            # DE-CuSum-style observation control: sample sparsely while there is no evidence.
            q = np.where(
                log_e_prev > 0,
                np.minimum(1.0, 2 * q_fixed),
                np.maximum(0.05, q_fixed / 2),
            )
        elif arm.kind == "full_feedback":
            q = np.ones(n)
        elif arm.kind == "oracle":
            q = q_oracle.copy()
            allow &= t >= np.where(
                onset < 0, horizon, onset
            )  # spends nothing before the true onset
        elif arm.kind == "raea":
            progress = t / horizon
            scheduled = np.zeros(n)
            for edge, level in RELEASE_SCHEDULE:
                scheduled = np.where(progress >= edge, level, scheduled)
            if cfg.kappa is not None:
                levels = np.array([0.0] + [lv for _, lv in RELEASE_SCHEDULE])
                index = np.searchsorted(levels, scheduled, side="left")
                early = levels[np.minimum(index + 1, len(levels) - 1)]
                trigger = log_e_prev >= cfg.kappa * LOG_THRESHOLD
                scheduled = np.where(trigger, early, scheduled)
            released_level = np.maximum(released_level, scheduled)  # never re-locks
            available = budget * ((1 - cfg.reserve) + cfg.reserve * released_level)
            allow &= available - spent + 1e-12 >= C_MAX
            if cfg.growth:
                eta = process.stake(t)
                r_hat = sum_a / WINDOW
                gain = growth_per_event(
                    Q_GRID[None, :], eta[:, None], r_hat[:, None], p_alt[:, None]
                )
                price = lam[:, None] * r_hat[:, None] * c_bar[:, None] * Q_GRID[None, :]
                q = Q_GRID[np.argmax(gain - price, axis=1)]
            else:
                q = q_fixed.copy()
        else:
            raise ValueError(f"unknown arm kind {arm.kind}")
        q = np.clip(q, 1e-6, 1.0)
        bound = M / q + EPSILON

        # ---- outcome step (current event revealed only after decisions) ----
        a_t = streams.disagreement[:, t]
        c_t = streams.tariff[:, t]
        query = allow & a_t & (streams.coin[:, t] < q)
        value = -EPSILON + np.where(query, streams.cost[:, t] / q, 0.0)
        process.update(t, value, bound, allow)
        spent += np.where(query, c_t, 0.0)
        labels += query
        if record_q:
            q_path[:, t], queried_path[:, t], bet_path[:, t] = q, query, allow
        if arm.kind != "full_feedback" and np.any(spent > budget + 1e-9):
            raise AssertionError("pathwise budget violated")
        log_e_now = process.log_e(t + 1)
        hit = (first_alarm < 0) & (log_e_now >= LOG_THRESHOLD) & allow
        first_alarm = np.where(hit, t, first_alarm)
        dollars_at_alarm = np.where(hit, spent, dollars_at_alarm)
        post_onset = (streams.onset >= 0) & (t >= streams.onset) & allow
        q_post_sum += np.where(post_onset, q, 0.0)
        q_post_count += post_onset
        # ---- update past-only windows ----
        slot = t % WINDOW
        sum_ac += a_t * c_t - window_ac[:, slot]
        sum_a += a_t - window_a[:, slot]
        window_ac[:, slot] = a_t * c_t
        window_a[:, slot] = a_t
        if arm.kind == "raea":
            compensator += a_t * q * c_t * allow
            envelope = budget * (t + 1) / horizon
            lam = np.maximum(
                0.0, lam + cfg.dual_step * lam0 * (compensator - envelope) / budget
            )
    return ReplayResult(
        first_alarm,
        labels,
        spent,
        exhausted_at,
        np.divide(
            q_post_sum, q_post_count, out=np.full(n, np.nan), where=q_post_count > 0
        ),
        process.log_e(horizon),
        budget,
        dollars_at_alarm,
        q_path,
        queried_path,
        bet_path,
    )


# ----------------------------------------------------------------------------------------------
# Metrics


def stream_metrics(streams: Streams, result: ReplayResult) -> dict[str, np.ndarray]:
    onset = streams.onset
    horizon = streams.disagreement.shape[1]
    alarm = result.first_alarm
    has_onset = onset >= 0
    alarmed = alarm >= 0
    detected = has_onset & alarmed & (alarm >= onset)
    false_alarm = alarmed & (~has_onset | (alarm < onset))
    horizon_left = np.where(has_onset, horizon - onset, 0)
    restricted = np.where(detected, alarm - onset, horizon_left).astype(float)
    restricted = np.where(has_onset & ~false_alarm, restricted, np.nan)
    end = np.where(alarmed, alarm + 1, horizon)
    excess = np.clip(np.nan_to_num(streams.expected, nan=0.0) - EPSILON, 0, None)  # unknown on real paths
    cum = np.concatenate([np.zeros((streams.n, 1)), np.cumsum(excess, axis=1)], axis=1)
    harm_exposure = cum[np.arange(streams.n), np.maximum(end, 0)]
    return {
        "detected": detected,
        "false_alarm": false_alarm,
        "restricted_delay": restricted,
        "delay": np.where(detected, alarm - onset, np.nan).astype(float),
        "labels": result.labels,
        "dollars": result.dollars,
        "budget": result.budget,
        "monitored_fraction": result.exhausted_at / horizon,
        "harm_exposure": harm_exposure,
        "q_mean_post_onset": result.q_mean_post_onset,
        "dollars_at_alarm": result.dollars_at_alarm,
        "log_e_final": result.log_e_final,
    }
