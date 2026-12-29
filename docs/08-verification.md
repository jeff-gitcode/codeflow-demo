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

Observed results are recorded in [`docs/evidence.md`](evidence.md) and [`docs/gate-report.md`](gate-report.md): 65 offline tests passed, 11/11 scenarios, probe 3/3, gate exit 0, faulted compare exit 1, reverted compare exit 0. Level B Phase 5: `4 passed in 83.13s` for real Playwright E2E, Allure reports 4/4 passed and browser-verified, and Playwright Trace Viewer opened.

Level B E2E/report commands:

```bash
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py
```

See [`docs/verification.md`](verification.md) for the per-layer matrix and [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md) for journey acceptance criteria.
