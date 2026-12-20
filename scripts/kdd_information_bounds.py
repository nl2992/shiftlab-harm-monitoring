"""Theorem 2 numerics: required labels, information budget, oracle LRT check. Writes docs/kdd_information_bounds.md"""
import numpy as np
from scipy.stats import binom

EPS, C, ALPHA, L = 0.1, 5.0, 0.05, 1200

def kl(a, b):
    a = min(max(a, 1e-12), 1 - 1e-12); b = min(max(b, 1e-12), 1 - 1e-12)
    return a * np.log(a / b) + (1 - a) * np.log((1 - a) / (1 - b))

def p_of(e, rho, c=C):
    return (1 + e / rho) / (c + 1)

def kappa(rho, e1, e0=EPS, c=C):
    return kl(p_of(e1, rho, c), p_of(e0, rho, c))

def max_power(nats, alpha=ALPHA):
    """Largest x with kl(x, alpha) <= nats (necessary condition from Theorem 2)."""
    if nats >= np.log(1 / alpha): return 1.0
    lo, hi = alpha, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if kl(m, alpha) <= nats else (lo, m)
    return lo

out = ["# Theorem 2 numerics (information bound for finite label budgets)", "",
       "Least-favourable null: excess exactly eps=0.1. Constant-excess alternatives (weak 0.14, moderate 0.20, strong 0.30). c=5, alpha=0.05, harm interval L=1200 events (horizon 2400, onset 50%).",
       "kappa(rho) = KL(Bern(p1)||Bern(p0)) per bought label with p = (1 + e/rho)/(c+1). Required labels for power x: kl(x, alpha)/kappa. Max power with N labels: largest x with kl(x,alpha) <= N kappa.", ""]
out += ["## Labels needed in the harm interval, by disagreement rate", "", "| rho | harm | kappa (nats/label) | labels for 50% | 80% | 90% | disagreements in interval (rho L) | max power with all rho L labels |", "|---|---|---|---|---|---|---|---|"]
for rho in (0.05, 0.08, 0.12, 0.25, 0.41, 0.60):
    for name, e1 in (("weak", 0.14), ("moderate", 0.20), ("strong", 0.30)):
        if p_of(e1, rho) > 1: continue
        k = kappa(rho, e1)
        need = [kl(x, ALPHA) / k for x in (0.5, 0.8, 0.9)]
        out.append(f"| {rho} | {name} | {k:.5f} | {need[0]:.0f} | {need[1]:.0f} | {need[2]:.0f} | {rho*L:.0f} | {max_power(rho*L*k):.2f} |")
out += ["", "## Finite budget: max power by label cap (strong harm, rho=0.41), any policy and any evidence engine", "", "| labels available in interval N | nats = N kappa | power ceiling |", "|---|---|---|"]
k = kappa(0.41, 0.30)
for N in (25, 50, 100, 200, 240, 480):
    out.append(f"| {N} | {N*k:.2f} | {max_power(N*k):.2f} |")
# oracle LRT check of the theorem on a binomial instance
out += ["", "## Check on an oracle likelihood-ratio test (N labels, p0 -> p1; moderate harm, rho=0.41)", "", "Bound requires kl(power, alpha_actual) <= N kappa for ANY level-alpha test.", "", "| N | alpha actual | power | kl(power, alpha) | N kappa | holds |", "|---|---|---|---|---|---|"]
p0, p1 = p_of(0.10, 0.41), p_of(0.20, 0.41); k = kl(p1, p0)
for N in (50, 100, 173, 300, 500, 1000):
    s = int(np.ceil(binom.isf(ALPHA, N, p0))) + 1
    a = binom.sf(s - 1, N, p0); pw = binom.sf(s - 1, N, p1)
    out.append(f"| {N} | {a:.3f} | {pw:.3f} | {kl(pw, a):.3f} | {N*k:.3f} | {'yes' if kl(pw, a) <= N*k + 1e-9 else 'NO'} |")
open("docs/kdd_information_bounds.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
