"""Serial dependence, burst patterns, onset timing, null calibration and delayed feedback.

Protocol: docs/temporal_protocol.md (frozen first).
  --smoke  pilot seeds only    --A --B --C  factorials    --null  calibration
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from run_fair_comparison import BUDGETS, EPS, EXCESS, FLOOR, N, RHO, STAKES, cp_upper, p_of

from shiftlab.dive import growth_theory as gt
from shiftlab.dive.delayed_feedback import EventOrderBuffer
from shiftlab.dive.experiment import _synthetic_label_costs
from shiftlab.dive.gated_monitor_comparison import replay_gated

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/temporal"
SEEDS = dict(A=range(67000000, 67000200), B=range(67100000, 67100200), C=range(67300000, 67300200),
             pilot=range(67200000, 67200100), null=range(67400000, 67402000))
PHIS, DELAY_REGIMES = (0.0, 0.5, 0.9), ("immediate", "fixed3", "fixed12", "uniform0_6", "bursty")


def stream(regime, pattern, phi, onset, harm, seed):
    rho0 = RHO[regime]
    rng = np.random.default_rng(seed)
    x = rng.standard_t(5, (N, 3)) / np.sqrt(5 / 3)
    t = np.arange(N)
    if pattern == "stable":
        rho_t = np.full(N, rho0)
    elif pattern == "burst":
        rho_t = np.where(t >= onset, 3 * rho0, rho0)
    elif pattern == "gradual":
        rho_t = rho0 * (1 + 2 * np.clip((t - onset) / 800, 0, 1))
    else:
        raise ValueError(pattern)
    u = rng.random(N)
    active = np.zeros(N, dtype=bool)
    prev = rng.random() < rho0
    for i in range(N):
        prob = rho_t[i] + phi * (1 - rho_t[i]) if prev else rho_t[i] * (1 - phi)
        prev = active[i] = u[i] < prob
    excess = EXCESS["before"] if pattern != "stable" else np.where(t >= onset, EXCESS[harm], EXCESS["before"])
    p = (1 + excess / rho0) / 6
    assert np.all((p >= 0) & (p <= 1))
    y = rng.random(N) < p
    cost = np.where(active, np.where(y, 5.0, -1.0), 0.0)
    return x, active, cost, _synthetic_label_costs(x)


def delays(kind, n, rng):
    if kind == "immediate":
        return np.zeros(n, dtype=int)
    if kind == "fixed3":
        return np.full(n, 3)
    if kind == "fixed12":
        return np.full(n, 12)
    if kind == "uniform0_6":
        return rng.integers(0, 7, n)
    return np.where(rng.random(n) < 0.9, 3, 60)


def buffered_alarm(queried, increments, alarm, d):
    """Run the EventOrderBuffer in wall-clock order; return (wall-clock release of the alarm event, max pending)."""
    n = len(queried)
    buf, resolve_at, pending_max, wall = EventOrderBuffer(), {}, 0, None
    for i in range(n):
        if queried[i]:
            resolve_at.setdefault(i + int(d[i]), []).append(i)
    for tau in range(n + int(d.max()) + 1):
        released = []
        if tau < n:
            released += buf.register(tau, float(tau), None if queried[tau] else float(increments[tau]))
        for i in resolve_at.get(tau, []):
            released += buf.resolve(i, available_time=float(tau), value=float(increments[i]))
        pending_max = max(pending_max, buf.pending_count)
        for r in released:
            if r.event_index == alarm:
                wall = float(tau)  # release time; available_time is only when that event's own value arrived
    return wall, pending_max


def one_task(task):
    regime, pattern, phi, onset, harm, budget, seed, with_delay = task
    x, active, cost, tariffs = stream(regime, pattern, phi, onset, harm, seed)
    coins = np.random.default_rng(seed + 9_173).random(N - 800)
    row = dict(regime=regime, pattern=pattern, phi=phi, onset=onset, harm=harm, budget=budget, seed=seed)
    results = {}
    for name, arm, queryable in (("gated", "gated_ht_paced", active), ("uniform", "gated_ht_fixed", np.ones_like(active))):
        res = replay_gated(arm=arm, x=x[800:], paired_cost=cost[800:], disagreement=queryable[800:], tariffs=tariffs[800:],
                           uniforms=coins, validation_disagreement=queryable[400:800],
                           validation_tariffs=tariffs[400:800], budget_rate=budget)
        row[f"{name}_alarm"] = -1 if res.first_alarm is None else int(res.first_alarm)
        row[f"{name}_labels"] = int(res.queried.sum())
        row[f"{name}_rows"] = len(res.queried)
        results[name] = res
    end = min(len(results["gated"].component_log_gains), len(results["uniform"].component_log_gains))
    for name, res in results.items():
        row[f"{name}_stake_mean"] = res.component_log_gains[:end][onset - 800 :].mean(axis=0).tolist() if end > onset - 800 else None
    if with_delay:
        res = results["gated"]
        rng = np.random.default_rng(seed + 31)
        for kind in DELAY_REGIMES:
            d = delays(kind, len(res.queried), rng)
            if res.first_alarm is None:
                row[f"delay_{kind}"] = None
                continue
            wall, pend = buffered_alarm(res.queried, res.increments, res.first_alarm, d)
            i0 = res.first_alarm
            ahead = max([0] + [int(j + d[j]) - i0 for j in np.flatnonzero(res.queried[: i0 + 1])])
            row[f"delay_{kind}"] = dict(wall=wall, event=int(res.first_alarm), expected_extra=ahead, pending=pend)
    return row


def pilot_stakes(patterns):
    out = {}
    for pattern, phi, regime in patterns:
        paths = [stream(regime, pattern, phi, 1600, "strong", s)[1:3] for s in SEEDS["pilot"]]
        a = np.concatenate([p[0][1600:] for p in paths]); c = np.concatenate([p[1][1600:] for p in paths])
        rho, d = float(a.mean()), c[a]
        pooled = np.concatenate([d, np.zeros(len(c) - len(d))])
        for r in BUDGETS:
            q = min(1.0, max(FLOOR, r / rho))
            vg = [gt.log_growth(s / (5 / q + EPS), rho=rho, q=q, eps=EPS, d=d) for s in STAKES]
            vu = [gt.log_growth(s / (5 / r + EPS), rho=1.0, q=r, eps=EPS, d=pooled) for s in STAKES]
            out[(pattern, phi, regime, r)] = (int(np.argmax(vg)), int(np.argmax(vu)), max(max(vg), 0) / max(max(vu), 1e-12))
    return out


def summarise(frame, stakes=None):
    boot = np.random.default_rng(20261215)
    rows = []
    for key, cell in frame.groupby(["pattern", "phi", "regime", "onset", "budget"]):
        pattern, phi, regime, onset, budget = key
        thr = onset - 800
        dg, du = (cell.gated_alarm >= thr).to_numpy(), (cell.uniform_alarm >= thr).to_numpy()
        diff = dg.astype(float) - du.astype(float)
        idx = boot.integers(len(diff), size=(10000, len(diff)))
        lo = float(np.quantile(diff[idx].mean(axis=1), 0.05))
        row = dict(pattern=pattern, phi=phi, regime=regime, onset=onset, budget=budget, streams=len(cell),
                   gated_detect=dg.mean(), uniform_detect=du.mean(), diff=diff.mean(), diff_lo95=lo,
                   gated_labels=cell.gated_labels.mean(), uniform_labels=cell.uniform_labels.mean(),
                   pre_onset_gated=int(((cell.gated_alarm >= 0) & (cell.gated_alarm < thr)).sum()),
                   pre_onset_uniform=int(((cell.uniform_alarm >= 0) & (cell.uniform_alarm < thr)).sum()))
        if stakes is not None and (pattern, phi, regime, budget) in stakes:
            kg, ku, pred = stakes[(pattern, phi, regime, budget)]
            g = np.array([v[kg] if v is not None else np.nan for v in cell.gated_stake_mean])
            u = np.array([v[ku] if v is not None else np.nan for v in cell.uniform_stake_mean])
            ok = ~np.isnan(g) & ~np.isnan(u)
            row["predicted"] = pred
            if ok.sum() and np.nanmean(u[ok]) > 0:
                row["growth_ratio"] = float(np.nanmean(g[ok]) / np.nanmean(u[ok]))
        rows.append(row)
    return pd.DataFrame(rows)


def delay_report(frame):
    rows = []
    for kind in DELAY_REGIMES:
        col = [v for v in frame[f"delay_{kind}"] if isinstance(v, dict) and v["wall"] is not None]
        gaps = np.array([v["wall"] - v["event"] for v in col])
        rows.append(dict(regime=kind, alarms=len(col), wall_minus_event_median=float(np.median(gaps)) if len(gaps) else np.nan,
                         wall_minus_event_max=float(gaps.max()) if len(gaps) else np.nan,
                         matches_prefix_formula=sum(1 for v in col if v["wall"] - v["event"] == v["expected_extra"]),
                         never_early=sum(1 for v in col if v["wall"] >= v["event"]),
                         pending_max=max([v["pending"] for v in col], default=0)))
    return pd.DataFrame(rows)


def run(tasks, name):
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        frame = pd.DataFrame(pool.map(one_task, tasks, chunksize=8))
    frame.to_pickle(OUT / f"{name}_streams.pkl")
    return frame


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "A", "B", "C", "null"):
        ap.add_argument(f"--{f}", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        tasks = [("sparse", pt, ph, 1600, "strong", 0.05, s, True) for pt in ("stable", "burst") for ph in (0.0, 0.9) for s in list(SEEDS["pilot"])[:10]]
        f = run(tasks, "smoke")
        print(summarise(f).round(3).to_string(index=False)); print(delay_report(f).to_string(index=False))
    if a.A:
        tasks = [(rg, "stable", ph, 1600, "strong", b, s, ph == 0.9 and rg in ("sparse", "low") and b == 0.05)
                 for rg in ("sparse", "low", "medium") for ph in PHIS for b in (0.05, 0.10) for s in SEEDS["A"]]
        f = run(tasks, "A")
        t = summarise(f, pilot_stakes([("stable", ph, rg) for ph in PHIS for rg in ("sparse", "low", "medium")]))
        t.to_csv(OUT / "A_summary.csv", index=False); print(t.round(3).to_string(index=False))
        dr = delay_report(f[f.phi.eq(0.9) & f.budget.eq(0.05)]); dr.to_csv(OUT / "delay_report.csv", index=False); print(dr.to_string(index=False))
    if a.B:
        tasks = [(rg, pt, ph, 1600, "strong", b, s, False) for pt in ("burst", "gradual") for rg in ("sparse", "low")
                 for ph in (0.0, 0.9) for b in (0.05, 0.10) for s in SEEDS["B"]]
        t = summarise(run(tasks, "B"), pilot_stakes([(pt, ph, rg) for pt in ("burst", "gradual") for ph in (0.0, 0.9) for rg in ("sparse", "low")]))
        t.to_csv(OUT / "B_summary.csv", index=False); print(t.round(3).to_string(index=False))
    if a.C:
        tasks = [("sparse", "stable", ph, on, "strong", b, s, False) for ph in PHIS for on in (1400, 2000, 2600) for b in (0.05, 0.10) for s in SEEDS["C"]]
        t = summarise(run(tasks, "C")); t.to_csv(OUT / "C_summary.csv", index=False); print(t.round(3).to_string(index=False))
    if a.null:
        tasks = [(rg, "stable", ph, 1600, "null_boundary", 0.05, s, False) for rg in ("sparse", "medium") for ph in PHIS for s in SEEDS["null"]]
        f = run(tasks, "null"); rows = []
        for (rg, ph), cell in f.groupby(["regime", "phi"]):
            for arm in ("gated", "uniform"):
                k = int((cell[f"{arm}_alarm"] >= 0).sum())
                rows.append(dict(regime=rg, phi=ph, arm=arm, streams=len(cell), false_alarms=k, rate=k / len(cell), cp_upper95=cp_upper(k, len(cell))))
        t = pd.DataFrame(rows); t.to_csv(OUT / "null_summary.csv", index=False); print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
