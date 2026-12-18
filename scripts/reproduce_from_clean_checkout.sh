#!/usr/bin/env bash
# Clean-checkout reproduction: clone the committed tree, install, run tests, rebuild the confirmatory figure and the manuscript PDF.
# Raw data and large run outputs are NOT in git (see docs/external_datasets_provenance.md); this script reproduces what the committed
# summaries support (tests, figure from committed CSV, PDF). Full reruns of each study use the runner named in its protocol.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
git clone -q "$SRC" "$TMP/repo"
cd "$TMP/repo"
python3 -m venv .venv && . .venv/bin/activate
pip install -q -e ".[dev]" 2>/dev/null || pip install -q -e . pytest matplotlib pandas
python -m pytest -q -x
python scripts/make_confirm_figure.py
(cd papers/paper1_decision_drift/manuscript && latexmk -pdf -interaction=nonstopmode main.tex >/dev/null && ! grep -q undefined main.log)
echo "REPRODUCED OK in $TMP/repo"
