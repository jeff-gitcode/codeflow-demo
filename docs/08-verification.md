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

Observed results are recorded in [`docs/evidence.md`](evidence.md) and [`docs/gate-report.md`](gate-report.md): 65 offline tests passed, 11/11 scenarios, probe 3/3, gate exit 0, faulted compare exit 1, reverted compare exit 0. Level B Phase 5: `4 passed in 83.13s` for real Playwright E2E, final Allure reports 5/5 passed (4 E2E + video) and browser-verified, Playwright Trace Viewer opened. Level B Phase 6: 83.07s narrated/subtitled video and 1280×720 4 fps GIF verified. Phase 7+ full live extension: probe 4/4, live tests 4 passed, and full five-role live workflow completed with 5 live calls in 19.29s and all quality checks passed.

Level B E2E/report commands:

```bash
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py
uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
```

Level B live model layer and full multi-role live workflow (optional local Ollama; marker `live` is excluded from default offline pytest):

```bash
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py --model llama3.2:3b
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
# Optional Promptfoo eval (separate CLI; Node >=22.22.0):
PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh
```

Observed: probe `4/4 checks passed` (llama3.2:3b report 2.42s/814 chars; qwen2.5:7b judge 6/6 accuracy 1.000; live workflow 5 role calls/12.16s, quality all passed); full workflow script `completed` (5 live calls, 19.29s, quality all passed); live tests `4 passed in 40.03s` direct / `4 passed in 45.28s` runner (final line `== all live model gates passed ==`). Promptfoo `0.128.0` config valid; `5 passed (100%)`, 25 assertions, `0 failed`/`0 errors`; calibration `1 passed` / `4 failed` (expected known-bad), `0 errors`. Default offline suite: `65 passed, 8 deselected`. Hosted Promptfoo CI remains **NOT VERIFIED**.

See [`docs/verification.md`](verification.md) for the per-layer matrix, [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md) for journey acceptance criteria, and [`docs/user-journey-video-evidence.md`](user-journey-video-evidence.md) for media evidence.
