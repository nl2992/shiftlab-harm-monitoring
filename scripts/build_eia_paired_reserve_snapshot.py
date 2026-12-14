"""Build EIA paired-reserve streams from an archive snapshot other than the registered one.

The registered builder (``build_eia_paired_reserve.py``) only accepts the 2026-10-20 archive
(SHA-256 ``3a6143c4...``). EIA republishes ``EBA.zip`` daily, so a fresh download differs. This
script hashes the archive on disk, uses the same registered windows and code, and writes to a
separate directory; the manifest records the archive hash so the snapshot is never mistaken for
the registered one.

Usage: python scripts/build_eia_paired_reserve_snapshot.py outputs/eia_paired_reserve_<date>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch

from shiftlab.dive.eia_paired_reserve import (
    ARCHIVE,
    RESPONDENTS,
    build_respondent_streams,
    load_series,
    write_streams,
)

REGISTERED_SHA256 = "3a6143c4bd853c3d6a9d9d3bb3ca7f1603a641835e9c7a050e5c8a927101936f"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with ARCHIVE.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    started = time.perf_counter()
    series = load_series(ARCHIVE, expected_sha256=sha)
    streams = []
    for respondent in RESPONDENTS:
        streams.extend(build_respondent_streams(series, respondent, device))
    write_streams(streams, args.out, device=device)
    manifest_path = args.out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["snapshot_archive_sha256"] = sha
    manifest["is_registered_snapshot"] = sha == REGISTERED_SHA256
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"sha256={sha} registered={sha == REGISTERED_SHA256}")
    print(f"device={device.type} runtime_s={time.perf_counter() - started:.1f}")


if __name__ == "__main__":
    main()
