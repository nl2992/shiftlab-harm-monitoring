"""Build the prospective EIA paired reserve streams (docs/eia_prospective_protocol.md).

Merge rule: the frozen archive supplies every hour up to the freeze cutoff (2026-10-19T17:00Z); the new
snapshot supplies only hours after it. Policies, tau, windows and simulation are the frozen code, unchanged.
Outcome-free facts only; no monitor is run here.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "src")]

import audit_eia_2026_holdout_readiness as audit  # noqa: E402
import shiftlab.dive.eia_paired_reserve as epr  # noqa: E402

NEW_ARCHIVE = ROOT / "data/raw/eia_prospective/EBA_prospective.zip"
OLD_SHA = "074c0004b2268a41fa86472a794169701afe0ca5acdf1a0b8a01b89b96008c8a"  # the Dec-13 snapshot the frozen streams were built from
NEW_SHA = "ea9ac4b426e85fba620393f931dde0eec97067e4e16e72d8581096f3a2c26070"
FROZEN_STREAMS = ROOT / "outputs/eia_paired_reserve_20261213"
OUT = ROOT / "outputs/eia_prospective"
CUTOFF = audit._epoch("2026-10-19T17:00:00Z")


def main() -> None:
    if OUT.exists() and any(OUT.iterdir()):
        raise SystemExit(f"{OUT} is not empty")
    old = epr.load_series(epr.ARCHIVE, expected_sha256=OLD_SHA)
    if hashlib.sha256(NEW_ARCHIVE.read_bytes()).hexdigest() != NEW_SHA:
        raise SystemExit("new archive hash mismatch")
    new = audit._read_selected_series(NEW_ARCHIVE)
    merged, added = {}, {}
    for sid, values in old.items():
        late = {k: v for k, v in new[sid].items() if k > CUTOFF}
        merged[sid] = {**values, **late}
        added[sid] = len(late)
    end = max(k for sid in merged for k in merged[sid])
    print("latest hour in merged series:", pd.Timestamp(end, unit="s", tz="UTC"))
    # Extend the registered splits and windows to the new end; nothing else changes.
    audit.SPLITS = audit.SPLITS + (("prospective", CUTOFF + 1, end),)
    epr._eligible_rows.__globals__["SPLITS"] = audit.SPLITS
    windows = epr.StreamWindows(**{**epr.WINDOWS.__dict__, "development_end": end})
    device = torch.device("cpu")
    streams = []
    for respondent in epr.RESPONDENTS:
        streams.extend(epr.build_respondent_streams(merged, respondent, device, windows))
    frozen = {(s.respondent, s.window): s for s in epr.read_streams(FROZEN_STREAMS)}
    report = {"cutoff_utc": "2026-10-19T17:00:00Z", "new_archive_sha256": NEW_SHA, "old_archive_sha256": OLD_SHA, "hours_added_by_series": added,
              "consistency": {}, "prospective": {}}
    keep = []
    for s in streams:
        if s.window == "2026":
            old_s = frozen[(s.respondent, "2026")]
            before = s.event_time <= CUTOFF
            same_time = np.array_equal(s.event_time[before], old_s.event_time)
            same_cost = same_time and np.array_equal(s.paired_cost[before], old_s.paired_cost)
            same_pred = same_time and np.array_equal(s.deployed_prediction[before], old_s.deployed_prediction)
            report["consistency"][s.respondent] = dict(events_before_cutoff=int(before.sum()), frozen_events=len(old_s.event_time),
                                                       same_event_times=bool(same_time), same_paired_cost=bool(same_cost),
                                                       same_frozen_predictions=bool(same_pred))
            after = ~before
            part = epr.PairedReserveStream(
                respondent=s.respondent, window="prospective", event_time=s.event_time[after], x=s.x[after],
                demand=s.demand[after], tau=s.tau, deployed_prediction=s.deployed_prediction[after],
                reference_prediction=s.reference_prediction[after], deployed_action=s.deployed_action[after],
                reference_action=s.reference_action[after], paired_cost=s.paired_cost[after],
                disagreement=s.disagreement[after], frozen_margin=s.frozen_margin[after])
            report["prospective"][s.respondent] = dict(events=int(after.sum()), disagreements=int(part.disagreement.sum()),
                                                       first=str(pd.Timestamp(part.event_time[0], unit="s", tz="UTC")),
                                                       last=str(pd.Timestamp(part.event_time[-1], unit="s", tz="UTC")))
            keep.append(part)
        elif s.window == "rehearsal_2024":
            keep.append(s)
    epr.write_streams(keep, OUT, device=device, archive_path=NEW_ARCHIVE)
    report['old_archive_sha256'] = OLD_SHA
    (OUT / "build_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
