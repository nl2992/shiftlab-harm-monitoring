"""Analytic (mean-field) pre-screen of allocation rules on the S3 schedule (charter A2).

Expected disagreements r_t, tariff 1, fixed stake eta = 0.2, evidence release off. Score:
predicted post-onset log-growth under the registered harm, over events with budget left.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from shiftlab.dive import pathwise_budget as pb

ROOT = Path(__file__).resolve().parents[1]
ETA = 0.2
BUDGET_RATE = 0.05


def mean_field(
    rule: str, config: pb.RAEAConfig | None = None, scenario: str = "S3"
) -> dict:
    spec = pb.G1_SCENARIOS[scenario]
    rate = np.full(pb.T, pb.R_BASE)
    if spec.burst:
        rate[spec.burst[0] : spec.burst[1]] = pb.R_BURST
    onset = spec.onset
    budget = BUDGET_RATE * pb.T
    q_fixed = min(1.0, BUDGET_RATE / pb.R_BASE)
    p_harm = (1 + pb.HARM_MEAN / pb.M) / 2
    p_alt = (1 + pb.ALT_MEAN / pb.M) / 2
    window = np.full(pb.WINDOW, pb.R_BASE)
    spent, score, q_path = 0.0, 0.0, np.zeros(pb.T)
    if rule == "raea":
        g0 = pb.growth_per_event(pb.Q_GRID, pb.STAKES.mean(), pb.R_BASE, p_alt)
        lam0 = next(
            (
                v
                for v in np.geomspace(1e-6, 1e3, 400)
                if pb.Q_GRID[np.argmax(g0 - v * pb.R_BASE * pb.Q_GRID)]
                <= q_fixed + 1e-12
            ),
            1e3,
        )
        lam, released, compensator = lam0, 0.0, 0.0
    for t in range(pb.T):
        r_hat = window.mean()
        available = budget
        if rule == "fixed":
            q = q_fixed
        elif rule == "paced":
            q = float(np.clip(BUDGET_RATE / max(r_hat, 1e-6), 0.10, 1.0))
        else:
            for edge, level in pb.RELEASE_SCHEDULE:
                if t / pb.T >= edge:
                    released = max(released, level)
            available = budget * ((1 - config.reserve) + config.reserve * released)
            if config.growth:
                gain = pb.growth_per_event(pb.Q_GRID, ETA, r_hat, p_alt)
                q = float(pb.Q_GRID[np.argmax(gain - lam * r_hat * pb.Q_GRID)])
            else:
                q = q_fixed
        allow = available - spent >= pb.C_MAX and budget - spent >= pb.C_MAX
        if allow:
            spent += rate[t] * q
            q_path[t] = q
            if t >= onset:
                score += float(pb.growth_per_event(q, ETA, rate[t], p_harm))
        if rule == "raea":
            compensator += rate[t] * q * allow
            lam = max(
                0.0,
                lam
                + config.dual_step
                * lam0
                * (compensator - budget * (t + 1) / pb.T)
                / budget,
            )
        window[t % pb.WINDOW] = rate[t]
    post = q_path[onset:]
    return {
        "score": score,
        "spent_before_onset": float(np.sum((rate * q_path)[:onset])),
        "post_onset_q_mean": float(post[post > 0].mean()) if np.any(post > 0) else 0.0,
        "post_onset_events_with_budget": int(np.sum(post > 0)),
    }


def main() -> None:
    rows = {"fixed": mean_field("fixed"), "paced": mean_field("paced")}
    for beta in (0.2, 0.3, 0.4):
        rows[f"raea_b{int(beta * 100)}"] = mean_field(
            "raea", pb.RAEAConfig(reserve=beta, kappa=None)
        )
        rows[f"reserveonly_b{int(beta * 100)}"] = mean_field(
            "raea", pb.RAEAConfig(reserve=beta, kappa=None, growth=False)
        )
    rows["raea_noreserve"] = mean_field("raea", pb.RAEAConfig(reserve=0.0, kappa=None))
    incumbent = max(rows["fixed"]["score"], rows["paced"]["score"])
    grid = {k: v["score"] for k, v in rows.items() if k.startswith("raea_b")}
    best = max(grid, key=grid.get)
    ratio = grid[best] / incumbent if incumbent > 0 else float("inf")
    result = {
        "rows": rows,
        "incumbent_score": incumbent,
        "best_grid": best,
        "ratio": ratio,
        "passes": bool(ratio >= 1.2),
    }
    out = ROOT / "outputs" / "pathwise_budget" / "prescreen"
    out.mkdir(parents=True, exist_ok=True)
    (out / "prescreen.json").write_text(json.dumps(result, indent=2) + "\n")
    for k, v in rows.items():
        print(
            f"{k:18s} score={v['score']:8.3f} pre-onset spend={v['spent_before_onset']:6.1f} "
            f"post q={v['post_onset_q_mean']:.3f} post events={v['post_onset_events_with_budget']}"
        )
    print(
        f"best grid {best}: ratio {ratio:.2f} -> {'PASS' if result['passes'] else 'FAIL'}"
    )


if __name__ == "__main__":
    main()
