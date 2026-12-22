"""P0.4: numeric check of the two-episode label requirements at the strong-harm benchmark (docs/kdd_frontier_theory.md)."""
from math import log
def kl(p, q): return p * log(p / q) + (1 - p) * log((1 - p) / (1 - q))
q, alpha, kappa = 0.9, 0.05, 0.01851
one = kl(q, alpha) / kappa
print(f"kl({q},{alpha}) = {kl(q, alpha):.4f} nats; kappa = {kappa}")
print(f"information-theoretic necessary labels, one episode  : kl/kappa   = {one:.1f}  -> {int(one) + 1}")
print(f"information-theoretic necessary labels, both episodes: 2kl/kappa  = {2 * one:.1f}  -> {int(2 * one) + 1}")
print("fixed equal-allocation oracle benchmark (exact randomised tests, docs/kdd_frontier_raw.txt): 240 labels per episode for ~0.90 power -> 480 total")
