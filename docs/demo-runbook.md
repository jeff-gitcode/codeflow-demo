# Demo Runbook — CodeFlow Workflow POC

1. Sync dependencies from the repository root:
   ```bash
   uv sync
   ```
2. Inspect the default specification catalog:
   ```bash
   uv run python -m codeflow_poc specs
   ```
   Expected: 8 constraints, 3 architecture docs, 0 product docs; 11 pending/empty specs; none active.
3. Run the article-inspired happy-path demo:
   ```bash
   uv run python -m codeflow_poc demo
   ```
   Expected highlighted values: `status=completed`, all four quality categories `passed`, `artifacts=5`, `prompt_snapshots=5`, `git_authorization=authorize_commit`, token usage `not_measured`.
4. Run the offline tests and target probe:
   ```bash
   uv run pytest -q
   uv run python scripts/probe_target.py
   ```
5. Run the one-command gate:
   ```bash
   RESULTS_DIR=results/final bash scripts/run_evals.sh
   ```
   Expected final line: `== all demo gates passed ==`
6. Demonstrate regression compare:
   ```bash
   uv run python scripts/prepare_regression_demo.py
   uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
   # exit 1 expected: S1 pass_to_fail
   uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
   # exit 0 expected: no regression
   ```
7. Demonstrate the fault-injected CLI demo:
   ```bash
   uv run python -m codeflow_poc demo --fault missing_test_evidence
   ```
   Expected: completed session with `acceptance:missing_evidence` and `run_evidence:missing_evidence` in the quality summary.

Out of scope: desktop/mobile UI, real model calls, real file/Git operations, browser E2E/report/video.
