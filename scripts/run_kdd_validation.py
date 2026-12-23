"""KDD validation-stage runner (V1 etc.). Usage: run_kdd_validation.py STAGE OUT.csv [reps]
STAGE grid_v1 | grid_base | h2h:<json of selected arms>. Seeds per docs/kdd_v1_protocol.md."""
from __future__ import annotations

import itertools, json, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from shiftlab.kdd.burst import EPS, StreamSpec, make_stream  # noqa: E402
from shiftlab.kdd.monitor import (DECuSumStyle, DELinearPace, DELinearPaceAccel, DELinearPaceReserveAccel, DEForecastPace, HorizonPacingOnly, PIDPacer, DERiskActive, DEPendCap, DEReserve, FixedGate, FixedReserve, FullFeedback, PacedGate, UniformHT, V1Reserve, V2TwoTimescale, V3EvidenceGrowth, run_monitor)  # noqa: E402

SCEN = ("harmful_burst", "benign_burst", "stable_null")
CONF_SCEN = ("harmful_burst", "silent_deterioration", "transient_harmful_burst", "benign_burst", "stable_null")


def cells(conf=False):
    return [dict(family=f, scenario=s, budget=r) for f in "AB" for s in (CONF_SCEN if conf else SCEN) for r in (0.05, 0.10, 0.20)]


def v1_arms():
    out = {}
    for f, k, ev, fb in itertools.product((0.2, 0.3, 0.5), (2.0, 3.0), (False, True), (0.8, 1.0)):
        out[f"v1|f={f}|k={k}|ev={int(ev)}|fb={fb}"] = (("v1", dict(f=f, kappa=k, use_evidence=ev, fallback=fb)), "sr")
    return out


def v2_arms():
    out = {}
    for k, up, dn, lam, (h, b) in itertools.product((2.0, 3.0), (1.5, 2.5), (0.5, 1.0), (0.0, 0.7), ((0.05, 0.001), (0.05, 0.002))):
        out[f"v2|k={k}|up={up}|dn={dn}|lam={lam}|h={h}|b={b}"] = (("v2", dict(kappa=k, up=up, down=dn, lam=lam, h=h, b=b)), "sr")
    return out


def v3_arms():
    out = {}
    for d, fc, kp, eng in itertools.product((0.1, 0.2, 0.3), ("slow", "avg"), (2.0, 4.0), ("mix", "sr")):
        out[f"v3|d={d}|fc={fc}|k={kp}|{eng}"] = (("v3", dict(delta=d, forecast=fc, kappa=kp)), eng)
    return out


def h2h_baselines():
    return {
        "fixed_reserve@sr|f=0.5|rel=0.6": (("fres", dict(reserve_frac=0.5, release_frac=0.6)), "sr"),
        "de_cusum@mix|h=0.05|b=0.001|boost=1.5": (("de", dict(h=0.05, b=0.001, on_boost=1.5)), "mix"),
        "de_cusum@sr|h=0.05|b=0.002|boost=1.5": (("de", dict(h=0.05, b=0.002, on_boost=1.5)), "sr"),
        "paced_gate@sr": (("paced", {}), "sr"),
        "v1|f=0.2|k=2.0|ev=1|fb=1.0": (("v1", dict(f=0.2, kappa=2.0, use_evidence=True, fallback=1.0)), "sr"),
    }


def base_arms():
    out = {"paced_gate@sr": (("paced", {}), "sr")}
    for f, rel in itertools.product((0.2, 0.3, 0.5), (0.4, 0.5, 0.6, 0.75)):
        out[f"fixed_reserve@sr|f={f}|rel={rel}"] = (("fres", dict(reserve_frac=f, release_frac=rel)), "sr")
    for h, b, bo in itertools.product((0.03, 0.05, 0.1), (0.0005, 0.001, 0.002), (1.5, 2.0, 3.0)):
        for eng in ("sr", "mix"):
            out[f"de_cusum@{eng}|h={h}|b={b}|boost={bo}"] = (("de", dict(h=h, b=b, on_boost=bo)), eng)
    return out


def build(spec):
    kind, kw = spec
    return {"fg": FixedGate, "uh": UniformHT, "ff": FullFeedback, "v1": V1Reserve, "v2": V2TwoTimescale, "v3": V3EvidenceGrowth, "paced": PacedGate, "fres": FixedReserve, "de": DECuSumStyle, "delin": DELinearPace, "dpace": HorizonPacingOnly, "dpid": PIDPacer, "delina": DELinearPaceAccel, "delinar": DELinearPaceReserveAccel, "dfore": DEForecastPace, "drisk": DERiskActive, "dres": DEReserve, "dpend": DEPendCap, "fg": FixedGate}[kind](**kw)


def work(a):
    idx, cell, reps, arms, base = a
    rows = []
    for rep in range(reps):
        spec = StreamSpec(cell["scenario"], family=cell["family"], harm="strong")
        st = make_stream(spec, base + 1000 * idx + rep)
        for name, (ps, eng) in arms.items():
            r = run_monitor(st, build(ps), cell["budget"], engine=eng)
            on = st.onset
            rows.append(dict(**cell, rep=rep, arm=name, detected=int(r.alarm is not None and on is not None and r.alarm >= on),
                             false_alarm=int(r.alarm is not None and (on is None or r.alarm < on)),
                             exhausted=int(r.exhausted), coverage=(r.stop / spec.n if r.exhausted else 1.0), delay=(r.alarm - on if r.alarm is not None and on is not None and r.alarm >= on else (spec.n - on if on else np.nan)),
                             spent_frac=r.spent / r.budget))
    return rows


if __name__ == "__main__":
    stage, out = sys.argv[1], Path(sys.argv[2])
    if stage == "grid_v1": arms, base, reps = v1_arms(), 71_000_000, 60
    elif stage == "grid_v2": arms, base, reps = v2_arms(), 71_600_000, 60
    elif stage.startswith("h2h_v2:"):
        allv2 = v2_arms(); arms = {n: allv2[n] for n in json.loads(stage.split(":", 1)[1])}
        arms.update(h2h_baselines()); base, reps = 71_800_000, 200
    elif stage == "grid_v3": arms, base, reps = v3_arms(), 71_900_000, 60
    elif stage.startswith("h2h_v3:"):
        a3 = v3_arms(); arms = {n: a3[n] for n in json.loads(stage.split(":", 1)[1])}
        arms.update(h2h_baselines())
        arms["v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002"] = v2_arms()["v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002"]
        base, reps = 71_950_000, 200
    elif stage == "confirm":
        arms = {"v2|k=3.0|up=1.5|dn=0.5|lam=0.0|h=0.05|b=0.002@sr": (("v2", dict(kappa=3.0, up=1.5, down=0.5, lam=0.0, h=0.05, b=0.002)), "sr"),
                "v1|f=0.2|k=2.0|ev=1|fb=1.0@sr": (("v1", dict(f=0.2, kappa=2.0, use_evidence=True, fallback=1.0)), "sr"),
                "v3|d=0.2|fc=slow|k=2.0@sr": (("v3", dict(delta=0.2, forecast="slow", kappa=2.0)), "sr"),
                "de_cusum@mix": (("de", dict(h=0.05, b=0.001, on_boost=1.5)), "mix"),
                "de_cusum@sr": (("de", dict(h=0.05, b=0.002, on_boost=1.5)), "sr"),
                "fixed_reserve@sr": (("fres", dict(reserve_frac=0.5, release_frac=0.6)), "sr"),
                "paced_gate@sr": (("paced", {}), "sr"), "paced_gate@mix": (("paced", {}), "mix"),
                "fixed_gate@mix": (("fg", {}), "mix"), "uniform_ht@mix": (("uh", {}), "mix"), "full_feedback@mix": (("ff", {}), "mix")}
        base, reps = 73_000_000, 300
    elif stage == "grid_base": arms, base, reps = base_arms(), 71_000_000, 60
    else:
        allarms = {**v1_arms(), **base_arms()}
        arms = {n: allarms[n] for n in json.loads(stage.split(":", 1)[1])}
        arms["fixed_gate@sr"] = (("fres", dict(reserve_frac=0.0, release_frac=0.0)), "sr")
        base, reps = 71_500_000, 200
    if len(sys.argv) > 3: reps = int(sys.argv[3])
    jobs = [(i, c, reps, arms, base) for i, c in enumerate(cells(stage == "confirm"))]
    with Pool(9) as p:
        res = [r for ch in p.imap_unordered(work, jobs) for r in ch]
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(res).to_csv(out, index=False); print("rows", len(res))
