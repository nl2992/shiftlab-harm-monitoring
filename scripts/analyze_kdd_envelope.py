"""Protocol 29 part H: simultaneous-coverage pressure envelope. Usage: [out.txt]"""
import sys, numpy as np
from scipy.stats import beta, binom
sys.path.insert(0, "scripts")
from shiftlab.kdd.burst import StreamSpec, make_stream
from shiftlab.kdd.monitor import DELinearPace, run_monitor
n, delta, QMIN = 2400, 0.05, 0.02; HPP = dict(h=0.03, b=0.002, on_boost=1.0); out = []
def P(s): print(s); out.append(s)
class L(DELinearPace):
    def reset(self, *a): super().reset(*a); self.K = []; self.raw = []
    def rate(self, ctx):
        q = super().rate(ctx); d = max(float(np.mean(self.win)), 1e-6); self.raw.append(self.boost * ctx.remaining / (max(self.nhr * ctx.n - ctx.t, 1) * d)); self.K.append((ctx.t, self.boost / d, q)); return q
def bound(Kt, t0, B, pimax, nf=0):
    Ks = np.asarray(Kt[:t0]); s = np.arange(t0); w = Ks / (n - s); piK = np.prod(1 - w); LK = w.sum()
    return (B * piK - np.sqrt(2 * (pimax * B * LK + QMIN * pimax ** 2 * nf) * np.log(1 / delta)) - (2 / 3) * pimax * np.log(1 / delta) - QMIN * pimax * nf) / B
def power(N, a=0.05, e1=0.30):
    p0 = (1 + 0.1 / 0.41) / 6; p1 = (1 + e1 / 0.41) / 6
    if N <= 0: return a
    s = int(binom.isf(a, N, p0)); tail = binom.sf(s, N, p0); g = (a - tail) / binom.pmf(s, N, p0); return float(binom.sf(s, N, p1) + g * binom.pmf(s, N, p1))
def paths(sc, tar, bud, base, N):
    M, Ks, Rt = [], [], []
    for rep in range(N):
        st = make_stream(StreamSpec(sc, family="A", harm="strong"), base + rep, tar); pol = L(**HPP); r = run_monitor(st, pol, bud, engine="sr", delay=25, drain=True, record=True, stop_at_alarm=False)
        t0 = st.onset; mu = st.rho * float(np.mean(st.val_price)); k = np.full(n, np.nan)
        for (t, c, q), raw in zip(pol.K, pol.raw):
            if q > 0 and QMIN < raw < 1.0: k[t] = c * mu[t]
        pre = k[:t0]; M.append(np.nanmax(pre) if np.isfinite(pre).any() else 0.0); Ks.append(k); Rt.append(1 - float(np.sum(st.price[:t0][r.queried[:t0]])) / r.budget)
    return np.array(M), np.array(Ks), np.array(Rt), t0
P("## Protocol 29 H: simultaneous-coverage envelope K* = 97.5th percentile of per-path maximum pressure (calibration 400 paths, validation 400 paths)")
for sc in ("benign_then_harm", "repeated_benign_then_harm"):
    for tar in ("unit", "variable"):
        for bud in (0.10, 0.20):
            Mc, Kc, _, t0 = paths(sc, tar, bud, 99_990_000, 400); Mv, _, Rv, _ = paths(sc, tar, bud, 99_991_000, 400)
            ks = float(np.quantile(Mc, 0.975)); cov = float(np.mean(Mv <= ks)); lo = float(beta.ppf(0.025, (Mv <= ks).sum(), 400 - (Mv <= ks).sum() + 1)) if (Mv <= ks).sum() else 0.0
            rng = np.random.default_rng(1); ku = float(np.percentile([np.quantile(Mc[rng.integers(0, 400, 400)], 0.975) for _ in range(500)], 95))
            pimax = 1.0 if tar == "unit" else 2.5; B = bud * n * (1.0 if tar == "unit" else 1.5)
            b_ks = bound(np.full(n, max(ks, 0.05)), t0, B, pimax); b_ku = bound(np.full(n, max(ku, 0.05)), t0, B, pimax)
            env = np.nan_to_num(np.nanpercentile(np.where(np.isnan(Kc), -np.inf, Kc), 99, axis=0), nan=1.0, neginf=1.0, posinf=1.0); b_env = bound(np.maximum(env, 0.05), t0, B, pimax)
            r0 = lambda f: max(f, 0.0) * 240.0 / 1.0 * (bud / 0.10) if tar == "unit" else max(f, 0.0) * 240.0 * (bud / 0.10)
            P(f"{sc:26s} {tar:8s} {bud:.2f} | K* {ks:.2f} (95% UCB {ku:.2f}) | validation coverage {cov:.3f} (exact lower {lo:.3f}) | R/B mean {Rv.mean():.3f} | guaranteed fraction: K* {b_ks:+.3f}, K*ucb {b_ku:+.3f}, per-step p99 envelope {b_env:+.3f}")
open(sys.argv[1] if len(sys.argv) > 1 else "docs/kdd_envelope_raw.txt", "w").write("\n".join(out) + "\n")
