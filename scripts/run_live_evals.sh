#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export DEMO_MODE="${DEMO_MODE:-deterministic}"
mkdir -p results

echo "== live model probe =="
uv run python scripts/probe_live_model.py

echo "== live model tests =="
uv run pytest -m live evals/test_live.py -q

echo "== all live model gates passed =="
