"""No-monitor pre-check of the second-generator settings (docs/second_generator_protocol.md).

Expected excess cost per stream before and after harm, on 20 pre-check streams, using the runner's
own feature draws. Run: PYTHONPATH=src:.:scripts python scripts/precheck_second_generator.py
"""

from __future__ import annotations

import numpy as np
from run_second_generator import SETTINGS
from scipy.special import expit

SEEDS = range(64000000, 64000020)


def main() -> None:
    for setting, (tau, delta) in SETTINGS.items():
        pre, post, rho = [], [], []
        for seed in SEEDS:
            x = np.random.default_rng(seed).standard_t(5, (3200, 3)) / np.sqrt(5 / 3)
            score = x[:, 0] + 0.6 * np.sin(2 * x[:, 1]) - 0.5
            probability = expit(score / 0.25)
            deployed, reference = probability >= tau, probability >= 1 / 6
            harm = delta * np.exp(-5 * np.abs(score)) * (np.arange(3200) >= 1600)
            q = expit((score + harm) / 0.25)
            excess = np.where(deployed, 1 - q, 5 * q) - np.where(reference, 1 - q, 5 * q)
            pre.append(excess[800:1600].mean())
            post.append(excess[1600:].mean())
            rho.append((deployed != reference)[800:].mean())
        passes = max(pre) <= 0.1 and (delta == 0 or min(post) > 0.1)
        print(
            f"{setting}: tau={tau} delta={delta} rho={np.mean(rho):.3f} "
            f"pre_max={max(pre):.3f} post_min={min(post):.3f} passes={passes}"
        )


if __name__ == "__main__":
    main()
