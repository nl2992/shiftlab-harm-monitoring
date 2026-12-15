"""Exploratory: where does the per-stream gain ratio fall below q/r? Fresh seeds 64300000-64300099.

E1 enumerates the query coin (path noise only). E2 samples the coin and keeps in-sample best-stake
selection (path + coin + selection), with a constant q, no pacing and no reserve stop.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from run_second_generator import CONFIRM_SEEDS, SETTINGS, stream

EPS, FLOOR = 0.1, 0.10
STAKES = np.array([0.05, 0.1, 0.2, 0.4, 0.8])[:, None]
BUDGETS = (0.02, 0.05, 0.1, 0.2)
ROOT = Path(__file__).resolve().parents[1]


def growth(active, cost, q, bound, coins=None):
    queried_log = np.log1p(STAKES * (-EPS + cost / q) / bound)
    skipped_log = np.log1p(STAKES * -EPS / bound)
    if coins is None:  # enumerate the coin
        rate = np.where(active, q, 0.0)
        per_event = rate * queried_log + (1 - rate) * skipped_log
    else:
        hit = active & (coins < q)
        per_event = np.where(hit, queried_log, skipped_log)
    return per_event.mean(axis=1)  # one value per stake


def main() -> None:
    gain = pd.read_csv(ROOT / "outputs/second_generator_confirm/gain.csv")
    rng = np.random.default_rng(20261215)
    rows = []
    for setting in (s for s in SETTINGS if s != "N"):
        paths = [stream(setting, s)[1:3] for s in CONFIRM_SEEDS]
        rho = float(np.mean([a[1600:].mean() for a, _ in paths]))
        for r in BUDGETS:
            q = min(1.0, max(FLOOR, r / rho))
            g1, u1, g2, u2, g3, u3, ge, ue = [], [], [], [], [], [], [], []
            for a, c in paths:
                a, c = a[1600:], c[1600:]
                one = np.ones_like(a)
                eg, eu = growth(a, c, q, 5 / q + EPS), growth(one, c, r, 5 / r + EPS)
                ge.append(eg)
                ue.append(eu)
                g1.append(eg.max())
                u1.append(eu.max())
                sg = growth(a, c, q, 5 / q + EPS, rng.random(len(a)))
                su = growth(one, c, r, 5 / r + EPS, rng.random(len(a)))
                g2.append(sg.max())
                u2.append(su.max())
                g3.append(sg)
                u3.append(su)
            kg, ku = int(np.mean(ge, axis=0).argmax()), int(np.mean(ue, axis=0).argmax())
            e3 = np.mean(np.array(g3)[:, kg]) / np.mean(np.array(u3)[:, ku])
            m = gain[(gain.setting == setting) & (gain.budget_rate == r)].iloc[0]
            rows.append(dict(setting=setting, r=r, q_over_r=q / r,
                             E1_path_only=np.mean(g1) / np.mean(u1),
                             E2_path_coin_selection=np.mean(g2) / np.mean(u2),
                             E3_coin_fixed_stake=e3,
                             measured_fresh=float(m.measured)))
    out = pd.DataFrame(rows)
    path = ROOT / "outputs/second_generator_diagnosis"
    path.mkdir(parents=True, exist_ok=True)
    out.to_csv(path / "finite_horizon.csv", index=False)
    print(out.round(2).to_string(index=False))
    print(out[["q_over_r", "E1_path_only", "E3_coin_fixed_stake", "E2_path_coin_selection", "measured_fresh"]].mean().round(2))


if __name__ == "__main__":
    main()
