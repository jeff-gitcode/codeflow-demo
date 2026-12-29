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

Observed results are recorded in [`docs/evidence.md`](evidence.md) and [`docs/gate-report.md`](gate-report.md): 65 offline tests passed, 11/11 scenarios, probe 3/3, gate exit 0, faulted compare exit 1, reverted compare exit 0. Level B Phase 5: `4 passed in 83.13s` for real Playwright E2E, final Allure reports 5/5 passed (4 E2E + video) and browser-verified, Playwright Trace Viewer opened. Level B Phase 6: 83.07s narrated/subtitled video and 1280×720 4 fps GIF verified.

Level B E2E/report commands:

```bash
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py
uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
```

Level B live model layer (optional local Ollama; marker `live` is excluded from default offline pytest):

```bash
uv run python scripts/probe_live_model.py
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
```

Observed: probe `3/3 checks passed` (llama3.2:3b report 6.15s; qwen2.5:7b judge 6/6 accuracy 1.000); live tests `3 passed in 30.92s` (runner `3 passed in 34.62s`, final line `== all live model gates passed ==`). Default offline suite: `65 passed, 7 deselected`.

See [`docs/verification.md`](verification.md) for the per-layer matrix, [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md) for journey acceptance criteria, and [`docs/user-journey-video-evidence.md`](user-journey-video-evidence.md) for media evidence.
