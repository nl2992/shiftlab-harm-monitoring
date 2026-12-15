"""Held-out-stake growth validation; see docs/heldout_stake_growth_protocol.md (frozen before this ran)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from run_second_generator import PILOT_SEEDS, SETTINGS, stream

from shiftlab.dive import growth_theory as gt

EPS, FLOOR = 0.1, 0.10
STAKES = (0.05, 0.1, 0.2, 0.4, 0.8)
BUDGETS = (0.02, 0.05, 0.1, 0.2)
TEST_SEEDS = range(65000000, 65000100)
ROOT = Path(__file__).resolve().parents[1]


def pilot_stake(d, rho, q, bound):
    vals = [gt.log_growth(s / bound, rho=rho, q=q, eps=EPS, d=d) for s in STAKES]
    return int(np.argmax(vals)), max(max(vals), 0.0)


def realised(active, cost, q, bound, coins, stakes):
    hit = active & (coins < q)
    out = []
    for s in stakes:
        lam = s / bound
        out.append(np.where(hit, np.log1p(lam * (-EPS + cost / q)), np.log1p(-lam * EPS)).mean())
    return np.array(out)


def main() -> None:
    boot = np.random.default_rng(20261215)
    rows = []
    for setting in (s for s in SETTINGS if s != "N"):
        pilot = [stream(setting, s)[1:3] for s in PILOT_SEEDS]
        pa = np.concatenate([a[1600:] for a, _ in pilot])
        pc = np.concatenate([c[1600:] for _, c in pilot])
        rho, d = float(pa.mean()), pc[pa]
        pooled = np.concatenate([d, np.zeros(len(pc) - len(d))])
        tests = [stream(setting, s) for s in TEST_SEEDS]
        for r in BUDGETS:
            q = min(1.0, max(FLOOR, r / rho))
            kg, g = pilot_stake(d, rho, q, 5 / q + EPS)
            ku, u = pilot_stake(pooled, 1.0, r, 5 / r + EPS)
            predicted = g / u if u > 0 else np.nan
            gm, um, gb, ub = [], [], [], []
            for seed, (_, a, c, _) in zip(TEST_SEEDS, tests, strict=True):
                a, c = a[1600:], c[1600:]
                coins = np.random.default_rng(seed + 9173).random((2, len(a)))
                rg = realised(a, c, q, 5 / q + EPS, coins[0], STAKES)
                ru = realised(np.ones_like(a), c, r, 5 / r + EPS, coins[1], STAKES)
                gm.append(rg[kg]); um.append(ru[ku]); gb.append(rg.max()); ub.append(ru.max())
            gm, um, gb, ub = map(np.array, (gm, um, gb, ub))
            idx = boot.integers(len(gm), size=(10000, len(gm)))
            mean_u = um[idx].mean(axis=1)
            ok = (mean_u > 0).all() and um.mean() > 0
            measured = gm.mean() / um.mean() if um.mean() > 0 else np.nan
            lo, hi = np.quantile(gm[idx].mean(axis=1) / mean_u, [0.025, 0.975]) if ok else (np.nan, np.nan)
            rows.append(dict(setting=setting, r=r, rho=rho, q=q, predicted=predicted, measured=measured,
                             lower=lo, upper=hi, rel_err=measured / predicted - 1 if predicted > 0 else np.nan,
                             insample_best=ub.mean() and gb.mean() / ub.mean() if ub.mean() > 0 else np.nan))
    out = pd.DataFrame(rows)
    path = ROOT / "outputs/heldout_stake_growth"
    path.mkdir(parents=True, exist_ok=True)
    out.to_csv(path / "results.csv", index=False)
    print(out.round(3).to_string(index=False))
    d = out.dropna(subset=["rel_err"])
    hi_r = d[d.r >= 0.10]
    print("defined", len(d), "of", len(out))
    print("r>=0.10 within 20%:", int((hi_r.rel_err.abs() <= 0.2).sum()), "of", len(hi_r))
    print("median |rel err|:", round(d.rel_err.abs().median(), 3))
    print("share measured<predicted:", round((d.rel_err < 0).mean(), 3))


if __name__ == "__main__":
    main()
