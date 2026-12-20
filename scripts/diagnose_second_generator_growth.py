"""Exploratory: exact growth on the second generator's post-onset cost law vs q/r and measured ratios.

Uses the pilot seeds (paths only, no monitor). Writes outputs/second_generator_diagnosis/diagnosis.csv.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from run_second_generator import PILOT_SEEDS, SETTINGS, stream

from shiftlab.dive import growth_theory as gt

ROOT = Path(__file__).resolve().parents[1]
EPS, FLOOR, STAKES = 0.1, 0.10, (0.05, 0.1, 0.2, 0.4, 0.8)
BUDGETS = (0.02, 0.05, 0.1, 0.2)


def main() -> None:
    gain = pd.concat(
        [pd.read_csv(ROOT / f"outputs/{n}/gain.csv").assign(block=b)
         for n, b in (("second_generator", "first"), ("second_generator_confirm", "fresh"))]
    )
    rows = []
    for setting in (s for s in SETTINGS if s != "N"):
        paths = [stream(setting, s)[1:3] for s in PILOT_SEEDS]
        active = np.concatenate([a[1600:] for a, _ in paths])
        cost = np.concatenate([c[1600:] for _, c in paths])
        rho, d = float(active.mean()), cost[active]
        for r in BUDGETS:
            q = min(1.0, max(FLOOR, r / rho))
            row = dict(setting=setting, r=r, rho=rho, q=q, q_over_r=q / r,
                       d_mean=float(d.mean()), d_sd=float(d.std()), d_skew=float(((d - d.mean()) ** 3).mean() / d.std() ** 3))
            pooled = np.concatenate([d, np.zeros(len(cost) - len(d))])
            g, lam_g = gt.optimal_growth(rho=rho, q=q, eps=EPS, d=d)
            u, lam_u = gt.optimal_growth(rho=1.0, q=r, eps=EPS, d=pooled)
            gg = gt.grid_growth(STAKES, 5 / q + EPS, rho=rho, q=q, eps=EPS, d=d)
            ug = gt.grid_growth(STAKES, 5 / r + EPS, rho=1.0, q=r, eps=EPS, d=pooled)
            row |= dict(exact_ratio=g / u if u > 0 else np.nan, grid_ratio=gg / ug if ug > 0 else np.nan,
                        g_exact=g, u_exact=u, g_grid=gg, u_grid=ug)
            for block in ("first", "fresh"):
                m = gain[(gain.setting == setting) & (gain.budget_rate == r) & (gain.block == block)]
                row[f"measured_{block}"] = float(m.measured.iloc[0])
            rows.append(row)
    out = pd.DataFrame(rows)
    path = ROOT / "outputs/second_generator_diagnosis"
    path.mkdir(parents=True, exist_ok=True)
    out.to_csv(path / "diagnosis.csv", index=False)
    pd.set_option("display.width", 220)
    print(out[["setting", "r", "rho", "q_over_r", "exact_ratio", "grid_ratio", "measured_first",
               "measured_fresh", "d_skew"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
