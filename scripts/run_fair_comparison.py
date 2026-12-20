"""Fair confirmatory comparison; protocol: docs/fair_comparison_protocol.md (frozen first).

  python run_fair_comparison.py --smoke      pilot seeds only, harness check, nothing confirmatory
  python run_fair_comparison.py --alt        300 alternative streams per cell
  python run_fair_comparison.py --null       2000 null streams per primary cell
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from shiftlab.dive import growth_theory as gt
from shiftlab.dive.experiment import _synthetic_label_costs
from shiftlab.dive.gated_monitor_comparison import replay_gated

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/fair_comparison"
EPS, FLOOR, ONSET, N = 0.1, 0.10, 1600, 3200
STAKES = (0.05, 0.1, 0.2, 0.4, 0.8)
BUDGETS = (0.02, 0.05, 0.10, 0.20)
RHO = {"sparse": 0.05, "low": 0.09, "medium": 0.25, "high": 0.40}
EXCESS = {"before": 0.05, "strong": 0.20, "weak": 0.14, "null_boundary": 0.10, "null_below": 0.05}
ALT_SEEDS, NULL_SEEDS, PILOT_SEEDS = range(66000000, 66000300), range(66100000, 66102000), range(66200000, 66200100)
PRIMARY_NULL = [(r, b) for r in ("sparse", "high") for b in (0.05, 0.20)]


def p_of(rho: float, excess: float) -> float:
    p = (1 + excess / rho) / 6
    assert 0 <= p <= 1, (rho, excess, p)
    return p


def stream(regime: str, harm: str, seed: int):
    """Features (tariffs only), disagreement, paired cost, tariffs for all 3200 events."""
    rho = RHO[regime]
    rng = np.random.default_rng(seed)
    x = rng.standard_t(5, (N, 3)) / np.sqrt(5 / 3)
    active = rng.random(N) < rho
    after = np.arange(N) >= ONSET
    p = np.where(after, p_of(rho, EXCESS[harm]), p_of(rho, EXCESS["before"]))
    y = rng.random(N) < p
    cost = np.where(active, np.where(y, 5.0, -1.0), 0.0)
    return x, active, cost, _synthetic_label_costs(x)


def one_task(task: tuple) -> dict:
    regime, harm, budget, seed = task
    x, active, cost, tariffs = stream(regime, harm, seed)
    coins = np.random.default_rng(seed + 9_173).random(N - 800)
    row = dict(regime=regime, harm=harm, budget=budget, seed=seed, rho_post=float(active[ONSET:].mean()))
    results = {}
    for name, arm, queryable in (("gated", "gated_ht_paced", active), ("uniform", "gated_ht_fixed", np.ones_like(active))):
        res = replay_gated(arm=arm, x=x[800:], paired_cost=cost[800:], disagreement=queryable[800:],
                           tariffs=tariffs[800:], uniforms=coins, validation_disagreement=queryable[400:800],
                           validation_tariffs=tariffs[400:800], budget_rate=budget)
        alarm = res.first_alarm
        row[f"{name}_alarm"] = -1 if alarm is None else int(alarm)
        row[f"{name}_labels"] = int(res.queried.sum())
        results[name] = res
    end = min(len(results["gated"].component_log_gains), len(results["uniform"].component_log_gains))
    row["prefix"] = end
    for name, res in results.items():
        gains = res.component_log_gains[: end]
        row[f"{name}_stake_mean"] = gains[ONSET - 800 :].mean(axis=0).tolist() if end > ONSET - 800 else None
    return row


def pilot_stakes() -> dict:
    out = {}
    for regime, rho in RHO.items():
        paths = [stream(regime, "strong", s)[1:3] for s in PILOT_SEEDS]
        a = np.concatenate([p[0][ONSET:] for p in paths])
        c = np.concatenate([p[1][ONSET:] for p in paths])
        rho_hat, d = float(a.mean()), c[a]
        pooled = np.concatenate([d, np.zeros(len(c) - len(d))])
        for r in BUDGETS:
            q = min(1.0, max(FLOOR, r / rho_hat))
            vals_g = [gt.log_growth(s / (5 / q + EPS), rho=rho_hat, q=q, eps=EPS, d=d) for s in STAKES]
            vals_u = [gt.log_growth(s / (5 / r + EPS), rho=1.0, q=r, eps=EPS, d=pooled) for s in STAKES]
            out[(regime, r)] = (int(np.argmax(vals_g)), int(np.argmax(vals_u)), max(max(vals_g), 0) / max(max(vals_u), 1e-12))
    return out


def cp_upper(k: int, n: int) -> float:
    return 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))


def summarise_alt(frame: pd.DataFrame, stakes: dict) -> pd.DataFrame:
    boot = np.random.default_rng(20261215)
    rows = []
    for (regime, harm, budget), cell in frame.groupby(["regime", "harm", "budget"]):
        det_g = ((cell.gated_alarm >= ONSET - 800)).to_numpy()
        det_u = ((cell.uniform_alarm >= ONSET - 800)).to_numpy()
        diff = det_g.astype(float) - det_u.astype(float)
        idx = boot.integers(len(diff), size=(10000, len(diff)))
        dl, dh = np.quantile(diff[idx].mean(axis=1), [0.05, 0.95])
        kg, ku, predicted = stakes[(regime, budget)]
        g = np.array([v[kg] if v is not None else np.nan for v in cell.gated_stake_mean])
        u = np.array([v[ku] if v is not None else np.nan for v in cell.uniform_stake_mean])
        gb = np.array([np.max(v) if v is not None else np.nan for v in cell.gated_stake_mean])
        ub = np.array([np.max(v) if v is not None else np.nan for v in cell.uniform_stake_mean])
        ok = ~np.isnan(g) & ~np.isnan(u)
        row = dict(regime=regime, harm=harm, budget=budget, streams=len(cell), predicted=predicted,
                   gated_detect=det_g.mean(), uniform_detect=det_u.mean(), diff=diff.mean(),
                   diff_lo90=dl, diff_hi90=dh, gated_labels=cell.gated_labels.mean(),
                   uniform_labels=cell.uniform_labels.mean(),
                   false_alarm_gated=int(((cell.gated_alarm >= 0) & (cell.gated_alarm < ONSET - 800)).sum()),
                   false_alarm_uniform=int(((cell.uniform_alarm >= 0) & (cell.uniform_alarm < ONSET - 800)).sum()))
        if ok.sum() and np.nanmean(u[ok]) > 0:
            row["growth_ratio"] = float(np.nanmean(g[ok]) / np.nanmean(u[ok]))
            i2 = boot.integers(ok.sum(), size=(10000, ok.sum()))
            gm, um = g[ok][i2].mean(axis=1), u[ok][i2].mean(axis=1)
            good = um > 0
            if good.mean() > 0.975:
                row["growth_lo975"] = float(np.quantile(gm[good] / um[good], 0.025))
            row["insample_ratio"] = float(np.nanmean(gb[ok]) / np.nanmean(ub[ok])) if np.nanmean(ub[ok]) > 0 else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def summarise_null(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (regime, harm, budget), cell in frame.groupby(["regime", "harm", "budget"]):
        for arm in ("gated", "uniform"):
            k = int((cell[f"{arm}_alarm"] >= 0).sum())
            rows.append(dict(regime=regime, harm=harm, budget=budget, arm=arm, streams=len(cell), false_alarms=k,
                             rate=k / len(cell), cp_upper95=cp_upper(k, len(cell))))
    return pd.DataFrame(rows)


def run(tasks, name):
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        frame = pd.DataFrame(pool.map(one_task, tasks, chunksize=8))
    frame.to_parquet(OUT / f"{name}_streams.parquet", index=False)
    return frame


def main() -> None:
    parser = argparse.ArgumentParser()
    for flag in ("smoke", "alt", "null"):
        parser.add_argument(f"--{flag}", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        tasks = [(rg, "strong", b, s) for rg in ("sparse", "high") for b in (0.05, 0.20) for s in list(PILOT_SEEDS)[:20]]
        frame = run(tasks, "smoke")
        print(summarise_alt(frame, pilot_stakes()).round(3).to_string(index=False))
    if args.alt:
        tasks = [(rg, "strong", b, s) for rg in RHO for b in BUDGETS for s in ALT_SEEDS]
        tasks += [(rg, "weak", b, s) for rg in RHO for b in (0.05, 0.10) for s in ALT_SEEDS]
        table = summarise_alt(run(tasks, "alt"), pilot_stakes())
        table.to_csv(OUT / "alt_summary.csv", index=False)
        print(table.round(3).to_string(index=False))
    if args.null:
        tasks = [(rg, h, b, s) for rg, b in PRIMARY_NULL for h in ("null_below", "null_boundary") for s in NULL_SEEDS]
        table = summarise_null(run(tasks, "null"))
        table.to_csv(OUT / "null_summary.csv", index=False)
        print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
