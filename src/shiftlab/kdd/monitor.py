"""Hard-capped gated HT monitor with pluggable past-only acquisition policies.

A policy sees only past events (disagreement indicator, whether queried, observed cost, tariff,
e-process state, remaining budget). rate(t) is called BEFORE event t is revealed, so the
propensity and the support bound 5/q+eps are predictable. The spend cap is enforced pathwise:
the monitor stops (coverage ends) as soon as remaining budget cannot cover the largest tariff.
"""

from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from dataclasses import dataclass

import numpy as np

import math
from time import perf_counter as _perf

from .burst import EPS, Stream

MAX_PRICE_VARIABLE = 2.5
STAKES = (0.05, 0.1, 0.2, 0.4, 0.8)


class FastEProcess:
    """Pure-python equal-weight stake mixture; numerically identical to PredictableBoundMeanEProcess."""

    def __init__(self, alpha: float = 0.05):
        self.thr = -math.log(alpha)
        self.lw = [0.0] * len(STAKES)
        self.log_e_value = 0.0

    @property
    def alarm(self) -> bool:
        return self.log_e_value >= self.thr

    def update(self, value: float, *, bound: float) -> float:
        r = value / bound
        lw = self.lw
        for i, k in enumerate(STAKES):
            f = 1.0 + k * r
            lw[i] += math.log(f) if f > 0 else -math.inf
        m = max(lw)
        self.log_e_value = (
            m + math.log(sum(math.exp(x - m) for x in lw) / len(lw)) if m > -math.inf else -math.inf
        )
        return self.log_e_value


class GrapaEngine:
    """GRAPA-style betting: predictable stake ~ past mean / past second moment (Kelly), clipped to [0, 0.5]."""

    def __init__(self, alpha: float = 0.05):
        self.thr = -math.log(alpha)
        self.s1 = self.s2 = 0.0
        self.log_e_value = 0.0

    @property
    def alarm(self) -> bool:
        return self.log_e_value >= self.thr

    def update(self, value: float, *, bound: float) -> float:
        r = value / bound
        lam = min(0.5, max(0.0, self.s1 / (self.s2 + 1e-3)))  # past-only
        self.log_e_value += math.log(1.0 + lam * r)
        self.s1 += r
        self.s2 += r * r
        return self.log_e_value


class StartedMixtureEngine:
    """SR-style mixture of fixed-stake components started at prespecified times (equal weights).

    Every component is an e-process under the null; an equal-weight mixture is one too. Inactive
    components (start not yet reached) have wealth 1. Maximising instead of averaging (CUSUM) is
    not an e-process, so the SR/mixture form is the valid one used here.
    """

    def __init__(self, alpha: float = 0.05, n: int = 2400, spacing: int = 200, stakes=(0.1, 0.4)):
        self.thr = -math.log(alpha)
        self.starts = list(range(0, n, spacing))
        self.stakes = stakes
        self.lw = [[0.0] * len(stakes) for _ in self.starts]
        self.t = 0
        self.log_e_value = 0.0

    @property
    def alarm(self) -> bool:
        return self.log_e_value >= self.thr

    def update(self, value: float, *, bound: float) -> float:
        r = value / bound
        vals = []
        for st, lws in zip(self.starts, self.lw):
            for j, lam in enumerate(self.stakes):
                if st <= self.t:
                    lws[j] += math.log(1.0 + lam * r)
                vals.append(lws[j])
        self.t += 1
        m = max(vals)  # log-sum-exp: wealth can exceed exp(709) on long post-alarm streams
        self.log_e_value = m + math.log(sum(math.exp(v - m) for v in vals) / len(vals))
        return self.log_e_value


ENGINES = {"mix": FastEProcess, "grapa": GrapaEngine, "sr": StartedMixtureEngine}


@dataclass
class Context:
    t: int
    n: int
    remaining: float  # remaining budget
    budget: float
    log_e: float
    target: float  # per-event spend target r * mean tariff
    val_rate: float  # validation disagreement rate
    mean_price: float
    reserve_remaining: float = 0.0
    last_r: float = 0.0  # sum of the normalised increments processed this tick (0 if none; several simultaneous reveals add, each counted once)
    pending: int = 0  # purchased labels not yet revealed (past-only; known to the monitor)
    max_price: float = 1.0  # DECLARED maximum tariff (what the engine enforces the cap with); policies may read it, never the realised prices
    proxy: float = 0.0  # current-event side signal (0 if the stream has none); known before the coin, independent of the label


class Policy:
    name = "policy"
    needs_gate = True  # False: every event is a query candidate (uniform HT)

    def reset(self, val_disagree, val_price, target: float, n: int, budget: float) -> None: ...
    def rate(self, ctx: Context) -> float: ...
    def observe(self, disagree: bool, price: float, queried: bool, ctx: Context) -> None: ...
    def reserve(self, ctx: Context) -> float:
        """Budget set aside from ordinary spending (default none)."""
        return 0.0

    def bound_q(self, q: float) -> float:
        """q used in the normalising bound B_t = c/q + eps. Must be measurable w.r.t. the PAST only; if q_t depends on the
        current proxy, return a past-measurable lower bound of q_t (otherwise the normalisation is correlated with the
        label and the e-process is not a supermartingale: V4 v1 failed calibration at 33% ever-alarm)."""
        return q


def _clip_q(q: float, lo: float = 0.02) -> float:
    return float(np.clip(q, lo, 1.0))


class FixedGate(Policy):
    name = "fixed_gate"

    def reset(self, val_disagree, val_price, target, n, budget):
        self.q = _clip_q(target / max(float(np.mean(val_disagree * val_price)), 1e-6))

    def rate(self, ctx):
        return self.q


class PacedGate(Policy):
    """Past-only 200-event window pacing, rate floor 0.10 (registered paced gating)."""

    name = "paced_gate"

    def reset(self, val_disagree, val_price, target, n, budget):
        self.target = target
        self.win = deque((np.asarray(val_disagree) * np.asarray(val_price))[-200:], maxlen=200)

    def rate(self, ctx):
        return float(np.clip(self.target / max(float(np.mean(self.win)), 1e-6), 0.10, 1.0))

    def observe(self, disagree, price, queried, ctx):
        self.win.append(float(disagree) * price)


class UniformHT(Policy):
    """Tightly bounded uniform HT: every event is a candidate at fixed rate r (bound 5/r+eps)."""

    name = "uniform_ht"
    needs_gate = False

    def reset(self, val_disagree, val_price, target, n, budget):
        self.q = _clip_q(target / float(np.mean(val_price)))

    def rate(self, ctx):
        return self.q


class FrontLoaded(FixedGate):
    """Fixed gate spending the whole budget at twice the nominal rate over the first half."""

    name = "front_loaded"

    def rate(self, ctx):
        return _clip_q(2 * self.q) if ctx.t < ctx.n // 2 else _clip_q(0.02)


class UniformTemporal(Policy):
    """Horizon-preserving: q = remaining budget / (remaining horizon * running disagreement cost)."""

    name = "uniform_temporal"

    def reset(self, val_disagree, val_price, target, n, budget):
        self.sum = float(np.sum(np.asarray(val_disagree) * np.asarray(val_price)))
        self.cnt = len(val_disagree)

    def rate(self, ctx):
        dem = max(self.sum / self.cnt, 1e-6)
        return _clip_q(ctx.remaining / (max(ctx.n - ctx.t, 1) * dem))

    def observe(self, disagree, price, queried, ctx):
        self.sum += float(disagree) * price
        self.cnt += 1


class FixedReserve(FixedGate):
    """Fixed gate on (1-f) of the budget; the protected reserve f is released at a calendar time."""

    name = "fixed_reserve"

    def __init__(self, reserve_frac: float = 0.3, release_frac: float = 0.5):
        self.f, self.rel = reserve_frac, release_frac

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.base = self.q
        self.q_routine = _clip_q((1 - self.f) * self.q)
        self.release_t = int(self.rel * n)

    def rate(self, ctx):
        if ctx.t < self.release_t:
            return self.q_routine
        # Reserve released: spend the remainder evenly over what is left of the horizon.
        dem = max(self.base * 1.0, 1e-6)
        return _clip_q(self.base * ctx.remaining / max(ctx.target * (ctx.n - ctx.t), 1e-9))

    def reserve(self, ctx):
        return self.f * ctx.budget if ctx.t < self.release_t else 0.0


class DECuSumStyle(FixedGate):
    """Data-efficient CUSUM-style ON/OFF acquisition (Banerjee-Veeravalli idea, adapted).

    A past-only statistic S rises with normalised increments while sampling (ON, S>=0) and drifts
    up by b per skipped step while OFF (S<0), so sampling resumes after about h/b steps. Only the
    acquisition mechanism is borrowed: false alarms are controlled by the e-process, not by the
    DE-CuSum average-run-length criterion, so this is NOT a like-for-like false-alarm comparison.
    """

    name = "de_cusum_style"

    def __init__(self, h: float = 0.05, b: float = 0.001, on_boost: float = 2.0, scale: float = 20.0, pending_aware: bool = False):
        self.h, self.b, self.boost, self.scale = h, b, on_boost, scale
        self.pa = pending_aware  # tracker 2 delay-adapted variant: never switch OFF while purchased labels are still unrevealed

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.S = 0.0

    def rate(self, ctx):
        return _clip_q(self.boost * self.q) if self.S >= 0 else 0.0

    def observe(self, disagree, price, queried, ctx):
        if self.S >= 0:
            self.S = max(self.S + self.scale * ctx.last_r, -self.h)
            if self.pa and ctx.pending > 0 and self.S < 0:
                self.S = 0.0
        else:
            self.S += self.b


class DELinearPace(DECuSumStyle):
    """T11 baseline: DE-CuSum ON/OFF with V2's horizon pacing (q = remaining / (events left x recent disagreement mass)) and no burst logic."""

    name = "de_linpace"

    def __init__(self, n_hat_ratio: float = 1.0, fixed_demand: bool = False, q_floor: float = 0.02, **kw):
        super().__init__(**kw)
        self.nhr = n_hat_ratio  # U12: assumed horizon = n_hat_ratio * true horizon (1.0 = known)
        self.fixed_demand, self.q_floor = fixed_demand, q_floor  # Protocol 20 ablations: demand fixed at its validation value; rate floor

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.win = deque((np.asarray(val_disagree) * np.asarray(val_price))[-400:], maxlen=400)
        self.d0 = max(float(np.mean(self.win)), 1e-6)

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        d = self.d0 if self.fixed_demand else max(float(np.mean(self.win)), 1e-6)
        return float(np.clip(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * d), self.q_floor, 1.0))

    def observe(self, disagree, price, queried, ctx):
        self.win.append(float(disagree) * price)
        super().observe(disagree, price, queried, ctx)


class PIDPacer(DECuSumStyle):
    """Protocol 17 comparator: feedback budget pacer in the style of advertising PID throttling. q_t = clip(q0 (1 + kp e_t + ki I_t), 0.02, 1) with
    q0 = (B / n) / m0 (the spend rate that exhausts B at the horizon under the validation demand m0), e_t = (R_t - B (1 - t / n)) / B the fraction of the budget
    ahead of the linear schedule and I_t = (1/100) sum_{s<=t} e_s. With pause=True the DE-CuSum ON/OFF statistic switches acquisition off as in HPP."""

    name = "pid_pace"

    def __init__(self, kp: float = 30.0, ki: float = 0.0, pause: bool = False, **kw):
        super().__init__(**kw)
        self.kp, self.ki, self.pause = kp, ki, pause

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        m0 = max(float(np.mean(np.asarray(val_disagree) * np.asarray(val_price))), 1e-6)
        self.q0 = (budget / max(n, 1)) / m0
        self.I = 0.0

    def rate(self, ctx):
        if self.pause and self.S < 0:
            return 0.0
        e = (ctx.remaining - ctx.budget * (1.0 - ctx.t / max(ctx.n, 1))) / max(ctx.budget, 1e-12)
        self.I += e / 100.0
        return float(np.clip(self.q0 * (1.0 + self.kp * e + self.ki * self.I), 0.02, 1.0))

    def observe(self, disagree, price, queried, ctx):
        if self.pause:
            super().observe(disagree, price, queried, ctx)


class HorizonPacingOnly(DELinearPace):
    """P0.1 ablation: hpp's horizon pacing with evidence pausing removed. The rate depends only on remaining budget, remaining horizon and the
    400-event demand estimate; the DE statistic S is never consulted, so negative evidence cannot turn acquisition off (h and b are inert)."""

    name = "pace_only"

    def rate(self, ctx):
        d = max(float(np.mean(self.win)), 1e-6)
        return float(np.clip(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * d), 0.02, 1.0))


class RollingHorizonHPP(DELinearPace):
    """P1.2 alternative (docs/kdd_robust_protocol.md amendment 2): HPP without a known horizon. The remaining horizon is assumed to equal the time elapsed
    (kappa * t, at least t_min events), so the policy never reads n. Evidence pausing and demand estimation are as in HPP; one frozen configuration."""

    name = "hpp_rolling"

    def __init__(self, kappa: float = 1.0, t_min: int = 200, **kw):
        super().__init__(**kw)
        self.kappa, self.tmin = kappa, t_min

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        d = max(float(np.mean(self.win)), 1e-6)
        return float(np.clip(self.boost * ctx.remaining / (max(self.kappa * ctx.t, self.tmin) * d), 0.02, 1.0))


class DoublingHorizonHPP(DELinearPace):
    """Protocol 22: HPP without a known horizon. The assumed horizon starts at h0 and doubles whenever t reaches it; during an epoch only the fraction `share` of
    the budget remaining at the epoch start is paced over the assumed remaining horizon, the rest is held for later epochs. The policy never reads n."""

    name = "hpp_doubling"

    def __init__(self, h0: int = 600, share: float = 0.5, **kw):
        super().__init__(**kw)
        self.h0, self.share = h0, share

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.H, self.hold, self.started = self.h0, None, False

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        while ctx.t >= self.H:
            self.H *= 2
            self.started = False
        if not self.started:
            self.hold, self.started = ctx.remaining * (1.0 - self.share), True
        d = max(float(np.mean(self.win)), 1e-6)
        eff = max(ctx.remaining - self.hold, 0.0)
        return float(np.clip(self.boost * eff / (max(self.H - ctx.t, 1) * d), 0.02, 1.0))


class DELinearPaceProbe(DELinearPace):
    """Protocol 24: HPP with a capped evidence probe. When the pause statistic turns acquisition on after an off period, buy at rate 1 until `probe_share` of the budget
    remaining at that moment is spent or acquisition turns off; total probe spending is capped at `probe_total` of the initial budget. Otherwise identical to HPP."""

    name = "hpp_probe"

    def __init__(self, probe_share: float = 0.10, probe_total: float = 0.25, **kw):
        super().__init__(**kw)
        self.ps, self.pt = probe_share, probe_total

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.B0, self.was_off, self.probe_left, self.probe_spent = budget, True, 0.0, 0.0
        self.last_rem = None

    def rate(self, ctx):
        if self.S < 0:
            self.was_off, self.probe_left = True, 0.0
            self.last_rem = ctx.remaining
            return 0.0
        if self.last_rem is not None and self.probe_left > 0.0:
            used = max(self.last_rem - ctx.remaining, 0.0); self.probe_left -= used; self.probe_spent += used
        self.last_rem = ctx.remaining
        if self.was_off:
            self.was_off = False
            if self.probe_spent < self.pt * self.B0:
                self.probe_left = min(self.ps * ctx.remaining, self.pt * self.B0 - self.probe_spent)
        if self.probe_left > 0.0:
            return 1.0
        return super().rate(ctx)


class DELinearPacePending(DELinearPace):
    """Protocol 28: HPP with a pending-aware pause. The pause statistic S is forecast forward by the purchased-but-unrevealed labels at the recent mean increment per
    revealed label (an exponential average over reveal ticks, alpha 0.05): acquisition is paused when S + scale * pending * mu < 0. Reads only the past, so validity is unchanged."""

    name = "hpp_pending"

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.mu = 0.0

    def rate(self, ctx):
        if self.S < 0 or self.S + self.scale * ctx.pending * self.mu < 0:
            return 0.0
        return super().rate(ctx)

    def observe(self, disagree, price, queried, ctx):
        if ctx.last_r != 0.0:
            self.mu += 0.05 * (ctx.last_r - self.mu)
        super().observe(disagree, price, queried, ctx)


class DELinearPaceFreeze(DELinearPace):
    """Protocol 25: HPP with an evidence-gated demand freeze. While the pause statistic S exceeds `h_up` (evidence is accumulating), the demand estimate used by the pacing
    rate is frozen at its value when S crossed `h_up`; otherwise it is the running mean as in HPP. Reads only the past, so validity is unchanged."""

    name = "hpp_freeze"

    def __init__(self, h_up: float = 0.05, **kw):
        super().__init__(**kw)
        self.h_up = h_up

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.frozen = None

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        d = max(float(np.mean(self.win)), 1e-6)
        if self.S > self.h_up:
            if self.frozen is None:
                self.frozen = d
            d = self.frozen
        else:
            self.frozen = None
        return float(np.clip(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * d), self.q_floor, 1.0))


class CertifiedHPP(DELinearPace):
    """Protocol 26: HPP with a certified demand estimate. The pacing rate divides by m_tilde, the empirical-Bernstein (Maurer-Pontil) upper confidence bound of the demand
    X = disagreement x price over the last `w_s` events (union bound over the horizon at level `delta_b`), so that, whenever the last w_s events are drawn from one demand level,
    the pacing pressure K_t = mu_t / m_tilde <= 1 with probability 1 - delta_b (Prop. certified envelope). Evidence pausing and rate clip as HPP."""

    name = "hpp_certified"

    def __init__(self, w_s: int = 100, delta_b: float = 0.05, **kw):
        super().__init__(**kw)
        self.ws, self.db = w_s, delta_b

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.xs = deque((np.asarray(val_disagree) * np.asarray(val_price))[-self.ws:], maxlen=self.ws)
        self.lnn = float(np.log(2.0 * max(n, 2) / self.db))

    def m_tilde(self, pimax):
        x = np.asarray(self.xs, float); w = len(x)
        if w < 2:
            return pimax
        v = float(np.var(x, ddof=1))
        return min(pimax, float(x.mean()) + float(np.sqrt(2.0 * v * self.lnn / w)) + 7.0 * pimax * self.lnn / (3.0 * (w - 1)))

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        pimax = float(getattr(ctx, "max_price", 1.0) or 1.0)
        m = max(self.m_tilde(pimax), 1e-6)
        return float(np.clip(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * m), self.q_floor, 1.0))

    def observe(self, disagree, price, queried, ctx):
        self.xs.append(float(disagree) * price)
        super().observe(disagree, price, queried, ctx)


class DEForecastPace(DECuSumStyle):
    """U11 baseline: forecast-aware pacing. Demand is forecast by a long-window mean (win events, default 2000) blended with the short 400-event mean
    (weight `w_long`), so a jump in disagreement mass is extrapolated less than in hpp. DE ON/OFF pausing as in hpp."""

    name = "de_forecast_pace"

    def __init__(self, win: int = 2000, w_long: float = 0.5, **kw):
        super().__init__(**kw)
        self.lw, self.wl = win, w_long

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        m = np.asarray(val_disagree) * np.asarray(val_price)
        self.short = deque(m[-400:], maxlen=400); self.long = deque(m[-self.lw:], maxlen=self.lw)

    def rate(self, ctx):
        if self.S < 0:
            return 0.0
        d = max((1 - self.wl) * float(np.mean(self.short)) + self.wl * float(np.mean(self.long)), 1e-6)
        return float(np.clip(self.boost * ctx.remaining / (max(ctx.n - ctx.t, 1) * d), 0.02, 1.0))

    def observe(self, disagree, price, queried, ctx):
        v = float(disagree) * price; self.short.append(v); self.long.append(v)
        super().observe(disagree, price, queried, ctx)


class DERiskActive(DECuSumStyle):
    """U11 baseline: matched-horizon active risk monitoring (a simple proxy). No pausing; the acquisition rate is the horizon-paced rate on the long-window
    demand times the risk ratio (recent disagreement mass / long-window mass)^gamma, so labels flow to periods of elevated disagreement."""

    name = "de_risk_active"

    def __init__(self, gamma: float = 1.0, **kw):
        super().__init__(**kw)
        self.g = gamma

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        m = np.asarray(val_disagree) * np.asarray(val_price)
        self.short = deque(m[-100:], maxlen=100); self.long = deque(m[-2000:], maxlen=2000)

    def rate(self, ctx):
        dl = max(float(np.mean(self.long)), 1e-6); ds = max(float(np.mean(self.short)), 1e-6)
        return float(np.clip(ctx.remaining / (max(ctx.n - ctx.t, 1) * dl) * (ds / dl) ** self.g, 0.02, 1.0))

    def observe(self, disagree, price, queried, ctx):
        v = float(disagree) * price; self.short.append(v); self.long.append(v)
        super().observe(disagree, price, queried, ctx)


class DELinearPaceAccel(DELinearPace):
    """Horizon-paced pausing with evidence-triggered acceleration (docs/kdd_accel_protocol.md).

    While ON, if the mean normalised increment over the last `win` events exceeds `thr` (past-only), the
    pacing rate is multiplied by `mult` (clipped to 1). Otherwise identical to DELinearPace.
    """

    name = "de_linpace_accel"

    def __init__(self, win: int = 100, thr: float = 0.05, mult: float = 4.0, **kw):
        super().__init__(**kw)
        self.aw, self.thr, self.mult = win, thr, mult

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.rw = deque([0.0] * self.aw, maxlen=self.aw)
        self.rsum = 0.0

    def rate(self, ctx):
        q = super().rate(ctx)
        if q > 0.0 and self.rsum / self.aw > self.thr:
            q = min(1.0, q * self.mult)
        return q

    def observe(self, disagree, price, queried, ctx):
        self.rsum += ctx.last_r - self.rw[0]
        self.rw.append(ctx.last_r)
        super().observe(disagree, price, queried, ctx)


class DELinearPaceReserveAccel(DELinearPaceAccel):
    """Protocol 9 (docs/kdd_protected_accel_protocol.md): evidence-triggered acceleration that may spend only above a protected linear reserve
    L_t = reserve_frac * B * (1 - t/n). An accelerated purchase (at most max_price) is allowed only when remaining - max_price >= L_t, so acceleration never
    takes the remaining budget below L_t; ordinary pacing is unchanged."""

    name = "de_linpace_reserve_accel"

    def __init__(self, reserve_frac: float = 0.5, **kw):
        super().__init__(**kw)
        self.rf = reserve_frac
        self.acc_log = []

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.acc_log = []

    def rate(self, ctx):
        q = DELinearPace.rate(self, ctx)
        if q > 0.0 and self.rsum / self.aw > self.thr:
            floor = self.rf * ctx.budget * (1.0 - ctx.t / max(ctx.n, 1))
            if ctx.remaining - ctx.max_price >= floor:
                self.acc_log.append((ctx.t, ctx.remaining, floor)); q = min(1.0, q * self.mult)
        return q


class DEReserve(DECuSumStyle):
    """T11 baseline: DE-CuSum ON/OFF with a protected calendar reserve (fraction f of the budget untouchable until release_frac of the horizon)."""

    name = "de_reserve"

    def __init__(self, reserve_frac: float = 0.3, release_frac: float = 0.5, **kw):
        super().__init__(**kw)
        self.f, self.rel = reserve_frac, release_frac

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self.release_t = int(self.rel * n)

    def reserve(self, ctx):
        return self.f * ctx.budget if ctx.t < self.release_t else 0.0


class DEPendCap(DECuSumStyle):
    """T11 baseline (pending-label-aware acquisition): DE-CuSum that stops buying while max_pending purchased labels are still unrevealed."""

    name = "de_pendcap"

    def __init__(self, max_pending: int = 25, **kw):
        super().__init__(**kw)
        self.mp = max_pending

    def rate(self, ctx):
        return 0.0 if ctx.pending >= self.mp else super().rate(ctx)


class V1Reserve(Policy):
    """Reserve-aware gating: protected reserve released by a past-only burst(+evidence) trigger."""

    name = "v1_reserve"

    def __init__(self, f=0.3, kappa=2.0, use_evidence=True, lam=0.7, fallback=0.8):
        self.f, self.kappa, self.use_ev, self.lam, self.fallback = f, kappa, use_evidence, lam, fallback

    def reset(self, val_disagree, val_price, target, n, budget):
        dp = np.asarray(val_disagree) * np.asarray(val_price)
        self.target, self.n = target, n
        self.pace = deque(dp[-200:], maxlen=200)
        self.slow = deque(dp[-400:], maxlen=400)
        self.fast = deque(dp[-50:], maxlen=50)
        self.released, self.release_t = False, None

    def _release_check(self, ctx):
        if self.released:
            return
        burst = np.mean(self.fast) >= self.kappa * max(np.mean(self.slow), 1e-6)
        ev = (not self.use_ev) or ctx.log_e >= self.lam
        if (burst and ev) or ctx.t >= self.fallback * self.n:
            self.released, self.release_t = True, ctx.t

    def rate(self, ctx):
        self._release_check(ctx)
        if not self.released:
            return float(np.clip((1 - self.f) * self.target / max(np.mean(self.pace), 1e-6), 0.10, 1.0))
        dem = max(float(np.mean(self.fast)), 1e-6)
        return float(np.clip(ctx.remaining / (min(400, ctx.n - ctx.t) * dem), 0.10, 1.0))

    def reserve(self, ctx):
        return 0.0 if self.released else self.f * ctx.budget

    def observe(self, disagree, price, queried, ctx):
        x = float(disagree) * price
        self.pace.append(x); self.slow.append(x); self.fast.append(x)


class V2TwoTimescale(Policy):
    """Two-timescale adaptive acquisition with horizon-preserving pacing and predictable pausing."""

    name = "v2_two_timescale"

    def __init__(self, kappa=2.0, up=2.0, down=0.5, lam=0.0, h=0.05, b=0.001, scale=20.0, pause=True, pending_aware=False):
        self.kappa, self.up, self.down, self.lam = kappa, up, down, lam
        self.h, self.b, self.scale = h, b, scale
        self.pause, self.pa = pause, pending_aware  # tracker 2 ablations: pause=False removes evidence-driven pausing; pending_aware as in DECuSumStyle

    def reset(self, val_disagree, val_price, target, n, budget):
        dp = np.asarray(val_disagree) * np.asarray(val_price)
        self.slow = deque(dp[-400:], maxlen=400)
        self.fast = deque(dp[-50:], maxlen=50)
        self.on_hist = deque([1.0] * 400, maxlen=400)
        self.S = 0.0

    def rate(self, ctx):
        ds, df = float(np.mean(self.slow)), float(np.mean(self.fast))
        burst = df >= self.kappa * max(ds, 1e-6)
        evid = ctx.log_e >= self.lam
        if burst and evid:
            self.S = max(self.S, 0.0)  # force ON
        on = self.S >= 0 or not self.pause
        self._on = on
        if not on:
            return 0.0
        q0 = ctx.remaining / (max(ctx.n - ctx.t, 1) * max(df, ds, 1e-6))
        m = self.up if (burst and evid) else (self.down if burst else 1.0)
        duty = max(float(np.mean(self.on_hist)), 0.25)
        return float(np.clip(m * q0 / duty, 0.02, 1.0))

    def observe(self, disagree, price, queried, ctx):
        x = float(disagree) * price
        self.slow.append(x); self.fast.append(x)
        self.on_hist.append(1.0 if self._on else 0.0)
        if self._on:
            self.S = max(self.S + self.scale * ctx.last_r, -self.h)
            if self.pa and ctx.pending > 0 and self.S < 0:
                self.S = 0.0
        else:
            self.S += self.b


class V4ProxyTwoTimescale(V2TwoTimescale):
    """V2 plus proxy-weighted acquisition: q_t = V2 rate * clip(1 + beta*z_t, lo, hi), z_t = standardised current proxy
    (running mean/sd over PAST disagreement proxies). Valid: q_t is measurable w.r.t. the past and the current proxy, the coin is
    independent of the label given those, and the bound uses the realised q_t. Uninformative proxies only add variance."""

    name = "v4_proxy"

    def __init__(self, beta=0.5, lo=0.3, hi=3.0, **kw):
        super().__init__(**kw)
        self.beta, self.lo, self.hi = beta, lo, hi

    def bound_q(self, q):
        return max(self._qfloor, 1e-12)

    def reset(self, val_disagree, val_price, target, n, budget):
        super().reset(val_disagree, val_price, target, n, budget)
        self._qfloor = 0.02
        self.pn, self.pm, self.pm2 = 0, 0.0, 0.0  # count, running mean, running mean of squares (past disagreement events)

    def rate(self, ctx):
        q = super().rate(ctx)
        self._qfloor = float(np.clip(q * self.lo, 0.02, 1.0)) if self.pn >= 20 else q  # past-measurable: q_base is a function of the past
        if q <= 0 or self.pn < 20:
            return q
        sd = max(np.sqrt(max(self.pm2 - self.pm ** 2, 0.0)), 1e-6)
        z = (ctx.proxy - self.pm) / sd
        return float(np.clip(q * np.clip(1 + self.beta * z, self.lo, self.hi), 0.02, 1.0))

    def observe(self, disagree, price, queried, ctx):
        super().observe(disagree, price, queried, ctx)
        if disagree:  # past statistics only include this event after it has happened
            self.pn += 1; self.pm += (ctx.proxy - self.pm) / self.pn
            self.pm2 += (ctx.proxy ** 2 - self.pm2) / self.pn


class V3EvidenceGrowth(Policy):
    """Allocate acquisition by expected log-evidence growth per unit of priced spend (see docs/kdd_v3_protocol.md)."""

    name = "v3_evidence_growth"
    GRID = np.array([0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0])

    def __init__(self, delta=0.2, forecast="slow", replan=25, lam_max=0.4, kappa=2.0):
        self.delta, self.forecast, self.replan, self.lam_max, self.kappa = delta, forecast, replan, lam_max, kappa
        self.cmax = 5.0

    def reset(self, val_disagree, val_price, target, n, budget):
        dp = np.asarray(val_disagree) * np.asarray(val_price)
        self.slow = deque(dp[-400:], maxlen=400)
        self.fast = deque(dp[-50:], maxlen=50)
        self.mu = 1e-3
        self.target = target

    def growth(self, q, rho):
        """Expected log-growth per event at rate q (vector) and disagreement demand rho."""
        c, eps, d = self.cmax, EPS, self.delta
        m1 = eps + d
        m2 = rho * (c * c + 1) / 2
        q = np.maximum(q, 1e-9)
        ev2 = eps * eps - 2 * eps * m1 + m2 / q
        B = c / q + eps
        lam = np.minimum(d * B / np.maximum(ev2, 1e-12), self.lam_max)
        g = lam * d / B - 0.5 * lam * lam * ev2 / (B * B)
        return np.where(self.GRID_ZERO(q), 0.0, g)

    @staticmethod
    def GRID_ZERO(q):
        return q <= 1e-9

    def _best_q(self, rho, mu):
        gain = self.growth(self.GRID, rho) - mu * rho * self.GRID
        return self.GRID[int(np.argmax(gain))]

    def _solve_mu(self, remaining, rem_h, rho_f):
        lo, hi = -12.0, 4.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            spend = rem_h * rho_f * self._best_q(rho_f, 10 ** mid)
            if spend > remaining:
                lo = mid
            else:
                hi = mid
        return 10 ** hi

    def rate(self, ctx):
        ds, df = float(np.mean(self.slow)), float(np.mean(self.fast))
        if ctx.t % self.replan == 0:
            rho_f = ds if self.forecast == "slow" else 0.5 * (ds + df)
            self.mu = self._solve_mu(ctx.remaining, max(ctx.n - ctx.t, 1), max(rho_f, 1e-6))
        q = float(self._best_q(max(df, 1e-6), self.mu))
        q0 = ctx.remaining / (max(ctx.n - ctx.t, 1) * max(df, ds, 1e-6))
        return min(q, float(self.kappa * q0)) if q > 0 else 0.0

    def observe(self, disagree, price, queried, ctx):
        x = float(disagree) * price
        self.slow.append(x); self.fast.append(x)


class Ration(Policy):
    """Rationed pacing (Theorem 4): q_t = min(1, a_t / dmax), a_t = remaining/(n-t) per-event allowance.

    dmax is a predictable upper bound on the conditional demand E[A_t P_t | past] (tariff units)."""

    name = "ration"

    def __init__(self, dmax=0.2):
        self.dmax = dmax

    def reset(self, *a):
        pass

    def rate(self, ctx):
        return float(min(1.0, ctx.remaining / (max(ctx.n - ctx.t, 1) * self.dmax)))


class FullFeedback(Policy):
    """Unmatched information reference: every disagreement labelled, budget not enforced."""

    name = "full_feedback"
    uncapped = True

    def reset(self, *a):
        pass

    def rate(self, ctx):
        return 1.0


@dataclass
class Result:
    alarm: int | None
    stop: int  # events processed (stopped at alarm, exhaustion, or horizon end)
    exhausted: bool
    spent: float
    budget: float
    log_e: np.ndarray
    q: np.ndarray
    queried: np.ndarray
    # P0.4 bookkeeping: acquisition requests vs released factors (all default 0 for legacy callers)
    n_requested: int = 0  # labels purchased
    n_released: int = 0  # purchased labels whose factor has been released to the e-process
    n_pending: int = 0  # purchased labels still unreleased at stop
    t_exhaust: int | None = None  # first event at which the budget could not afford the max tariff
    t_final_reveal: int | None = None  # event at which the last purchased label was released (None if none)


def run_monitor(
    stream: Stream, policy: Policy, budget_rate: float, alpha: float = 0.05,
    stop_at_alarm: bool = True, record: bool = False, engine: str = "mix", delay: int = 0,
    stamps: list | None = None, drain: bool = False, max_price: float | None = None,
    delays: np.ndarray | None = None, order: str = "reveal",
) -> Result:
    """delay: fixed label delay in events; factors are applied in event order when revealed (T1 remark b).

    drain (P0.4): when the acquisition budget is exhausted, keep releasing already-purchased
    labels (one factor per further event, no new purchases) until the horizon or an alarm.
    Default False reproduces all earlier results (pending labels dropped at exhaustion).
    max_price (P0.5): declared max tariff; default stream.max_price, else legacy inference.
    delays (Phase 4): per-event integer reveal delays (label of event t is revealed at clock t + delays[t]); factors are applied in
    REVEAL order (ties by event order). A constant array equals delay=d exactly. Validity needs delays non-informative (ND) and
    conditionally independent labels (LCI), see docs/kdd_theory.md T5; outcome-dependent delays are a stress test.
    order (T01): 'reveal' (default) or 'prefix' (event order; factor of t released once every event <= t is revealed, i.e. reveal
    time max_{s<=t}(s+delays[s])). Prefix order is the chronological-prefix fallback whose validity needs only the acquisition-time null."""
    if delays is not None and order == "prefix":  # T01 fallback: apply factors in EVENT order, each only once its whole prefix is revealed
        _t = np.arange(len(delays)); delays = np.maximum.accumulate(_t + np.asarray(delays)) - _t
    elif order not in ("reveal", "prefix"):
        raise ValueError(order)
    spec = stream.spec
    n = spec.n
    mean_price = float(np.mean(stream.val_price))
    target = budget_rate * mean_price
    budget = target * n
    if max_price is None:
        max_price = stream.max_price
    if max_price is None:
        max_price = float(MAX_PRICE_VARIABLE if spec.family == "B" or stream.price.std() > 0 else 1.0)
    max_price = float(max_price)
    n_req = n_rel = 0
    t_final = None
    t_exh = None
    cmax = spec.cmax
    policy.cmax = cmax
    policy.reset(stream.val_disagree, stream.val_price, target, n, budget)
    proc = StartedMixtureEngine(alpha, n, spacing=max(200, n // 12)) if engine == "sr" else ENGINES[engine](alpha)
    uncapped = getattr(policy, "uncapped", False)
    spent, alarm, exhausted, log_e = 0.0, None, False, 0.0
    le, qs, qd = [], [], []
    pending = deque()
    heap: list = []
    rand = delays is not None
    delay = delay or (1 if rand else 0)  # truthy => delayed mode
    stop = n
    ctx = Context(0, n, budget, budget, 0.0, target, float(np.mean(stream.val_disagree)), mean_price, max_price=max_price)

    def _push(t, v, b, f):
        """Queue the factor of event t and return the factors revealed by clock t (reveal order)."""
        if rand:
            heappush(heap, (t + int(delays[t]), t, v, b, f))
            out = []
            while heap and heap[0][0] <= t:
                _, _, v0, b0, f0 = heappop(heap)
                out.append((v0, b0, f0))
            return out
        pending.append((v, b, f))
        return [pending.popleft()] if len(pending) > delay else []

    for t in range(n):
        if stamps is not None:
            stamps.append(_perf())
        remaining = budget - spent
        if not uncapped and remaining + 1e-12 < max_price:  # hard cap: cannot afford the largest tariff
            exhausted, stop, t_exh = True, t, t
            if drain and rand:
                while heap:
                    if heap[0][0] >= n:  # U02: labels revealed at or after the horizon are not released
                        break
                    rt, _, v0, b0, f0 = heappop(heap)
                    log_e = proc.update(v0, bound=b0)
                    n_rel += f0
                    if f0:
                        t_final = max(rt, t)
                    if proc.alarm and alarm is None:
                        alarm = max(rt, t)
                        if stop_at_alarm:
                            stop = alarm + 1
                            break
            elif drain and delay:  # release already-purchased labels, one per further event, no new purchases
                for k in range(len(pending)):
                    if t + k >= n:  # U02: labels revealed at or after the horizon are not released
                        break
                    v0, b0, f0 = pending.popleft()
                    log_e = proc.update(v0, bound=b0)
                    n_rel += f0
                    if f0:
                        t_final = t + k
                    if proc.alarm and alarm is None:
                        alarm = t + k
                        if stop_at_alarm:
                            stop = t + k + 1
                            break
            break
        ctx.t, ctx.remaining, ctx.log_e = t, remaining, log_e
        ctx.last_r = 0.0  # P0.2: policies see only increments processed THIS tick (no stale value on ticks without a reveal)
        ctx.pending = n_req - n_rel
        ctx.proxy = float(stream.proxy[t]) if stream.proxy is not None else 0.0
        ctx.reserve_remaining = policy.reserve(ctx)
        q = policy.rate(ctx)
        # protected reserve: ordinary spending may not eat into it
        if ctx.reserve_remaining > 0 and remaining - max_price < ctx.reserve_remaining:
            q = 0.0 if remaining - max_price < ctx.reserve_remaining else q
        cand = bool(stream.disagree[t]) if policy.needs_gate else True
        query = bool(cand and q > 0 and stream.coins[t] < q)
        bound = cmax / max(policy.bound_q(q), 1e-12) + EPS if q > 0 else None  # bound_q: past-measurable lower bound of q (== q unless the rate uses the current proxy)
        if q <= 0:  # no acquisition this step: increment is -eps on known-zero agreements only
            # With q=0 the unbiased HT estimate is unavailable for disagreements; treat as
            # skipped step (factor 1, no evidence). Predictable, so validity is preserved.
            if delay:
                for v0, b0, f0 in _push(t, 0.0, 1.0, 0):  # factor 1, kept in order
                    n_rel += f0
                    if f0:
                        t_final = t
                    log_e = proc.update(v0, bound=b0)
                    ctx.last_r += v0 / b0
            else:
                log_e = proc.log_e_value
            if record:
                le.append(log_e); qs.append(0.0); qd.append(False)
            policy.observe(bool(stream.disagree[t]), float(stream.price[t]), False, ctx)
            if delay and proc.alarm and alarm is None:
                alarm = t
                if stop_at_alarm:
                    stop = t + 1
                    break
            continue
        if cand:
            value = -EPS + ((float(stream.cost[t]) / q) if query else 0.0)
        else:
            value = -EPS
        if abs(value) > bound:
            value = float(np.copysign(bound, value))
        if delay:
            for v0, b0, f0 in _push(t, value, bound, int(query)):
                n_rel += f0
                if f0:
                    t_final = t
                log_e = proc.update(v0, bound=b0)
                ctx.last_r += v0 / b0
        else:
            log_e = proc.update(value, bound=bound)
            ctx.last_r = value / bound
        if query:
            spent += float(stream.price[t])
            n_req += 1
            if not delay:
                n_rel += 1
                t_final = t
        policy.observe(bool(stream.disagree[t]), float(stream.price[t]), query, ctx)
        if record:
            le.append(log_e); qs.append(q); qd.append(query)
        if proc.alarm and alarm is None:
            alarm = t
            if stop_at_alarm:
                stop = t + 1
                break
    assert uncapped or spent <= budget + 1e-9, "hard budget violated"
    return Result(
        alarm, stop, exhausted, spent, budget,
        np.asarray(le), np.asarray(qs), np.asarray(qd, dtype=bool),
        n_requested=n_req, n_released=n_rel, n_pending=n_req - n_rel, t_exhaust=t_exh, t_final_reveal=t_final,
    )


def make_arm(name: str) -> tuple[Policy, str]:
    """'policy' or 'policy@engine' (engine in mix, grapa, sr)."""
    pol, _, eng = name.partition("@")
    return POLICIES[pol](), (eng or "mix")


POLICIES = {
    "uniform_ht": UniformHT,
    "fixed_gate": FixedGate,
    "paced_gate": PacedGate,
    "front_loaded": FrontLoaded,
    "uniform_temporal": UniformTemporal,
    "fixed_reserve": FixedReserve,
    "de_cusum_style": DECuSumStyle,
    "pace_only": HorizonPacingOnly,
    "pid_pace": PIDPacer,
    "hpp_rolling": RollingHorizonHPP,
    "full_feedback": FullFeedback,
    "v1_reserve": V1Reserve,
    "v2_two_timescale": V2TwoTimescale,
    "v3_evidence_growth": V3EvidenceGrowth,
    "ration": Ration,
}
