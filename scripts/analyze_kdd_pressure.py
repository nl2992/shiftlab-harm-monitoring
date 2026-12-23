"""P0.6: pacing pressure K_t = c * mu_t / m_t of the implemented HPP under the known synthetic generator laws, and a direct check of
Proposition 3 (budget left at onset) on HPP paths. Usage: [out.txt]. Fresh seeds 98,000,000+ (protocol: docs/kdd_budget_theorem_hpp.md)."""
import sys
import numpy as np
from scipy.stats import beta  # noqa: F401
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DELinearPace, run_monitor

n, delta, QMIN = 2400, 0.05, 0.02
PATHS = 200
HPP = dict(h=0.03, b=0.002, on_boost=1.0)
out = []
def P(s): print(s); out.append(s)

class LoggedHPP(DELinearPace):
    def reset(self, *a):
        super().reset(*a); self.K = []; self.raw = []; self.mu_scale = float(np.mean(a[1]))
    def rate(self, ctx):
        q = super().rate(ctx)
        d = max(float(np.mean(self.win)), 1e-6)
        self.raw.append(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * d)); self.K.append((ctx.t, self.boost / d, q))
        return q

def bound(Kt, t0, B, pimax, nf=0):  # floor terms charged only on the nf steps where the rate floor binds (nf = 0 in every path of this analysis, see docs/kdd_floor_raw.txt)
    Ks = np.asarray(Kt[:t0]); s = np.arange(t0); w = Ks / (n - s)
    piK = np.prod(1 - w); LK = w.sum()
    return (B * piK - np.sqrt(2 * (pimax * B * LK + QMIN * pimax ** 2 * nf) * np.log(1 / delta)) - (2 / 3) * pimax * np.log(1 / delta) - QMIN * pimax * nf) / B

cells = [(sc, tar, bud) for sc in ("benign_then_harm", "repeated_benign_then_harm", "benign_burst") for tar in ("unit", "variable") for bud in (0.10, 0.20)]
P("## Pacing pressure of HPP (K_t = on_boost * mu_t / m_t, mu_t from the generator, m_t the 400-event demand estimate) and Proposition 3 on HPP paths")
P("cell: scenario, tariffs, budget | pre-onset pressure on unclipped, unpaused steps: median, p99, max, share>1 | share of steps at the floor | R(t0)/B mean, q05 | bound K=1, bound K=Kmax, bound K_t(p99 envelope) | frac paths below each")
for sc, tar, bud in cells:
    Ks, Rt0, floor_share, onset = [], [], [], None
    for rep in range(PATHS):
        seed = 98_000_000 + rep  # same seeds across cells (paired by rep)
        st = make_stream(StreamSpec(sc, family="A", harm="strong"), seed, tar)
        pol = LoggedHPP(**HPP)
        r = run_monitor(st, pol, bud, engine="sr", delay=25, drain=True, record=True, stop_at_alarm=False)
        t0 = st.onset if st.onset is not None else n // 2; onset = t0
        mu = st.rho * float(np.mean(st.val_price))
        k = np.full(n, np.nan)
        for (t, c_over_d, q), raw in zip(pol.K, pol.raw):
            if q > 0 and QMIN < raw < 1.0: k[t] = c_over_d * mu[t]
            elif q > 0 and raw <= QMIN: pass
        Ks.append(k)
        spent = float(np.sum(st.price[:t0][r.queried[:t0]])); Rt0.append(1 - spent / r.budget)
        q = np.asarray(r.q); floor_share.append(float(np.mean(np.isclose(q[:t0][q[:t0] > 0], QMIN))) if (q[:t0] > 0).any() else 0.0)
    K = np.array(Ks); pre = K[:, :onset]; v = pre[~np.isnan(pre)]
    if v.size == 0:  # every pre-onset step is clipped at q = 1 (spends no more than the unclipped formula): (P) holds vacuously
        P(f"{sc:26s} {tar:8s} {bud:.2f} | all steps clipped at q=1 | R(t0)/B mean {np.mean(Rt0):.3f} q05 {np.quantile(Rt0, .05):.3f}"); continue
    env = np.nan_to_num(np.nanpercentile(np.where(np.isnan(K), -np.inf, K)[:, :], 99, axis=0), nan=1.0, neginf=1.0, posinf=1.0)
    env = np.clip(np.maximum(env, 0.0), 0.0, None); env_pad = np.maximum(env, 0.05)
    pimax = 1.0 if tar == "unit" else 2.5; B = bud * n * (1.0 if tar == "unit" else 1.5)
    b1 = bound(np.ones(n), onset, B, pimax); bmax = bound(np.full(n, v.max()), onset, B, pimax); benv = bound(env_pad, onset, B, pimax)
    R = np.array(Rt0)
    P(f"{sc:26s} {tar:8s} {bud:.2f} | {np.median(v):.2f} {np.percentile(v, 99):.2f} {v.max():.2f} {np.mean(v > 1):.3f} | {np.mean(floor_share):.3f} | {R.mean():.3f} {np.quantile(R, .05):.3f} | {b1:+.3f} {bmax:+.3f} {benv:+.3f} | {np.mean(R < b1):.3f} {np.mean(R < bmax):.3f} {np.mean(R < benv):.3f}")
open(sys.argv[1] if len(sys.argv) > 1 else "docs/kdd_pressure_raw.txt", "w").write("\n".join(out) + "\n")
