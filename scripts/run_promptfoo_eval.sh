#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PROMPTFOO_BIN="${PROMPTFOO_BIN:-promptfoo}"
OUT_DIR="${PROMPTFOO_OUT_DIR:-results/promptfoo}"
mkdir -p "$OUT_DIR"

if ! command -v "$PROMPTFOO_BIN" >/dev/null 2>&1 && [ ! -x "$PROMPTFOO_BIN" ]; then
  echo "Promptfoo CLI not found: set PROMPTFOO_BIN or install promptfoo (Node >=22.22.0)." >&2
  exit 127
fi

echo "== promptfoo validate =="
"$PROMPTFOO_BIN" validate config -c evals/promptfoo/promptfooconfig.yaml

echo "== promptfoo eval =="
set +e
"$PROMPTFOO_BIN" eval \
  -c evals/promptfoo/promptfooconfig.yaml \
  -o "$OUT_DIR/eval.json" \
  --no-cache --no-share
eval_status=$?
set -e

uv run python - "$OUT_DIR/eval.json" "$eval_status" <<'PY'
import json
import sys

path, eval_status = sys.argv[1], int(sys.argv[2])
with open(path, encoding="utf-8") as handle:
    data = json.load(handle)
stats = data.get("results", {}).get("stats", {})
successes = stats.get("successes")
failures = stats.get("failures")
errors = stats.get("errors")
valid = all(isinstance(value, int) and value >= 0 for value in (successes, failures, errors))
print(
    f"promptfoo eval: successes={successes}, failures={failures}, errors={errors}, "
    f"exit={eval_status}"
)
if not valid or successes + failures == 0 or errors or failures or eval_status != 0:
    raise SystemExit(1)
PY
