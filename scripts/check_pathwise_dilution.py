"""Charter A3.5: is post-onset evidence per dollar independent of the query rate?

For each arm on the S3 development streams, sum the post-onset log-factors of each fixed
stake and divide by post-onset label dollars. If the ratio is flat across arms that run at
very different post-onset q, the operative failure is exhaustion, not bound dilution.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from shiftlab.dive import pathwise_budget as pb

ROOT = Path(__file__).resolve().parents[1]
SEEDS = range(65_100_000, 65_100_100)


def main() -> None:
    streams = pb.generate_g1(pb.G1_SCENARIOS["S3"], SEEDS, pb.HARM_MEAN)
    onset = pb.G1_SCENARIOS["S3"].onset
    arms = [a for a in pb.standard_arms({"raea_reserveonly": pb.RAEAConfig(growth=False)})
            if a.engine == "plain" and a.kind != "full_feedback"]
    rows = {}
    for budget in (0.05, 0.10, 0.20):
        for arm in arms:
            r = pb.replay(streams, arm, budget, alt_mean=pb.ALT_MEAN, record_q=True)
            value = -pb.EPSILON + np.where(r.queried_path, streams.cost / r.q_path, 0.0)
            bound = pb.M / r.q_path + pb.EPSILON
            post = slice(onset, pb.T)
            dollars = float((r.queried_path[:, post] * streams.tariff[:, post]).sum())
            per_stake = {}
            for stake in pb.STAKES:
                gain = np.where(r.bet_path[:, post], np.log1p(stake * value[:, post] / bound[:, post]), 0)
                per_stake[f"{stake:g}"] = float(gain.sum() / dollars) if dollars > 0 else None
            q_post = r.q_path[:, post][r.bet_path[:, post]]
            rows[f"{arm.name}@{budget}"] = {
                "post_onset_dollars_per_stream": dollars / streams.n,
                "post_onset_q_mean": float(q_post.mean()) if q_post.size else None,
                "gain_per_dollar_by_stake": per_stake,
            }
    out = ROOT / "outputs" / "pathwise_budget" / "dilution_check"
    out.mkdir(parents=True, exist_ok=True)
    (out / "dilution.json").write_text(json.dumps(rows, indent=2) + "\n")
    for name, row in rows.items():
        g = row["gain_per_dollar_by_stake"]
        print(f"{name:32s} $post={row['post_onset_dollars_per_stream']:7.1f} "
              f"q_post={row['post_onset_q_mean'] or 0:.3f} "
              + " ".join(f"{k}:{(v if v is not None else float('nan')):+.4f}" for k, v in g.items()))


if __name__ == "__main__":
    main()
