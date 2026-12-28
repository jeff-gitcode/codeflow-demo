# 08 — Verification

Run:

```bash
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
```

Observed results are recorded in [`docs/evidence.md`](evidence.md) and [`docs/gate-report.md`](gate-report.md): 60 tests passed, 11/11 scenarios, probe 3/3, gate exit 0, faulted compare exit 1, reverted compare exit 0. See [`docs/verification.md`](verification.md) for the per-layer matrix.
