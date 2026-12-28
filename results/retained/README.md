# Retained Evidence Snapshots

Small committed evidence snapshots from the deterministic Level A POC. Full gate and regression outputs remain reproducible under ignored `results/final/` and `results/regression-demo/` directories.

| File | Source command | Observed summary |
|---|---|---|
| `run_export.json` | `RESULTS_DIR=results/final bash scripts/run_evals.sh` (or `scripts/run_suite.py --export results/final/run_export.json`) | 11/11 scenarios passed; no fault |
| `regression-baseline.json` | `uv run python scripts/prepare_regression_demo.py` | 11/11 passed |
| `regression-faulted.json` | `uv run python scripts/prepare_regression_demo.py` | 10/11 passed; S1 failed with `missing_test_evidence` |
| `regression-reverted.json` | `uv run python scripts/prepare_regression_demo.py` | 11/11 passed |

Run exports include generated `run_id`/`timestamp` fields from the production run; scenario counts and pass/fail fields are the retained assertions. Retention policy: [`docs/build-contract.md`](../../docs/build-contract.md#evidence-retention-policy).

Not retained/committed: generated `results/final/`, `results/regression-demo/`, `.venv/`, caches, or large media.
