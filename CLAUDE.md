# Repository Agent Notes — CodeFlow Workflow POC

- This repo is a deterministic local Python POC of the linked CodeFlow article workflow. Default runtime is standard-library only; do not add model/network/cloud dependencies unless a scope decision records it.
- Read `README.md`, `docs/input-requirements.md`, `docs/build-contract.md`, `docs/implementation-plan.md`, and `docs/system-architecture.md` before changes.
- Setup: `uv sync`. Offline tests: `uv run pytest -q` (65). Probe: `uv run python scripts/probe_target.py`. Full gate: `RESULTS_DIR=results/final bash scripts/run_evals.sh`.
- UI/E2E/evidence: `uv run streamlit run ui/app.py`; `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q`; `uv run python scripts/generate_allure_report.py`; `uv run python scripts/verify_allure_report.py`; `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` (`--post-only` reuses raw clips).
- Optional live model layer: `uv run python scripts/probe_live_model.py`; `uv run python scripts/run_live_workflow.py --model llama3.2:3b`; `uv run pytest -m live evals/test_live.py -q`; `bash scripts/run_live_evals.sh` (requires local Ollama + models; excluded from default offline pytest).
- Human gates are invariants: clarification cards must be resolved and the start phrase must be exactly `确认启动 Super Agent`; never bypass. Spec approval requires a named human; product documents preserve original text and reject AI rewrites; missing evidence must remain `missing_evidence`.
- Keep tests/scenarios deterministic and independent of model calls; token usage is `not_measured` by design.
- Evidence honesty: report only observed commands/results; never fabricate pass counts, screenshots, CI runs, or hosted status; label unexecuted items `NOT VERIFIED`.
- Scope is Level B (approved after the Level A baseline): Phase 5 Streamlit dashboard + Playwright E2E + Allure evidence, Phase 6 narrated/subtitled journey video + GIF, Phase 7 optional local Ollama live model/judge layer, and full five-role live workflow (`WorkflowSession(execution_mode="live")`) are implemented. Keep the deterministic Level A gate green.
- Template pack and `starter/` live under `template/`; do not mix pack docs into the POC root or leave nested duplicate projects. Validate Markdown links after changes.
- Do not commit `.venv`, caches, `.env`, or generated results; retain only deliberate small evidence artifacts per the documented retention policy.
