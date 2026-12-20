"""T01 counterexample tests: when is a product of (1+lam_k V_k) valid in reveal order vs event (prefix) order?
Toy with full labels (q=1) so only the ORDER matters. eps=0.1, alpha=0.05. Seeds 87,000,000+.
Label models (both have E[C_t | earlier-event labels] <= eps, i.e. the acquisition/event-order null holds):
  indep : C_t iid Bernoulli(eps)
  negpair: pairs (C1,C2): C1~Bern(eps); C2|C1=1 ~ Bern(eps), C2|C1=0 ~ Bern(eps-delta)  [event-order null holds, reverse order does not]
Bettor: predictable in the processing order; if the already-processed partner of an event had label 1, bet lam on it, else 0.
Orders: event (prefix) vs reveal (random delays swap the two events of a pair with prob ~1/2)."""
import sys, numpy as np
from scipy.stats import beta
EPS, ALPHA, LAM, DELTA = 0.1, 0.05, 0.8, 0.05
def cp_hi(k, n): return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
def sim(label, order, npairs, reps, seed, delay_mean=3.0):
    rng = np.random.default_rng(seed); hits = 0
    for _ in range(reps):
        c1 = (rng.random(npairs) < EPS).astype(int)
        p2 = np.where(c1 == 1, EPS, EPS - DELTA) if label == "negpair" else np.full(npairs, EPS)
        c2 = (rng.random(npairs) < p2).astype(int)
        if label == "indep": c2 = (rng.random(npairs) < EPS).astype(int)
        C = np.empty(2 * npairs, int); C[0::2], C[1::2] = c1, c2
        t = np.arange(2 * npairs)
        d = rng.geometric(1 / delay_mean, 2 * npairs)
        idx = np.argsort(t + d, kind="stable") if order == "reveal" else t
        W, done, bad = 1.0, {}, False
        for j in idx:
            partner = j ^ 1
            lam = LAM if (partner in done and done[partner] == 1) else 0.0
            W *= 1 + lam * (C[j] - EPS); done[j] = C[j]
            if W >= 1 / ALPHA: bad = True; break
        hits += bad
    return hits
if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; npairs = 4000; out = []
    for label in ("indep", "negpair"):
        for order in ("prefix", "reveal"):
            k = sim(label, order, npairs, reps, 87_000_000 + (label == "negpair") * 1000 + (order == "reveal") * 500)
            out.append(f"{label:8s} order={order:6s}: false alarms {k}/{reps} = {k/reps:.4f}  CP upper {cp_hi(k, reps):.4f}  (alpha {ALPHA})")
    print("\n".join(out)); open("docs/kdd_reveal_order_raw.txt", "w").write("\n".join(out) + "\n")
