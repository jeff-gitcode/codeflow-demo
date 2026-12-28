# Repository Agent Notes — CodeFlow Workflow POC

- This repo is a deterministic local Python POC of the linked CodeFlow article workflow. Default runtime is standard-library only; do not add model/network/cloud dependencies unless a scope decision records it.
- Read `README.md`, `docs/input-requirements.md`, `docs/build-contract.md`, `docs/implementation-plan.md`, and `docs/system-architecture.md` before changes.
- Setup: `uv sync`. Offline tests: `uv run pytest -q`. Probe: `uv run python scripts/probe_target.py`. Full gate: `RESULTS_DIR=results/final bash scripts/run_evals.sh`.
- Human gates are invariants: clarification cards must be resolved and the start phrase must be exactly `确认启动 Super Agent`; never bypass. Spec approval requires a named human; product documents preserve original text and reject AI rewrites; missing evidence must remain `missing_evidence`.
- Keep tests/scenarios deterministic and independent of model calls; token usage is `not_measured` by design.
- Evidence honesty: report only observed commands/results; never fabricate pass counts, screenshots, CI runs, or hosted status; label unexecuted items `NOT VERIFIED`.
- Scope is currently Level A (gate-only). UI/E2E/report/video/live-model layers are out of scope unless a new decision is recorded in `docs/build-contract.md`.
- Template pack and `starter/` will move to `template/` in Phase 1; do not leave nested duplicate projects or mixed pack docs in the POC root. Validate Markdown links after moves.
- Do not commit `.venv`, caches, `.env`, or generated results; retain only deliberate small evidence artifacts per the documented retention policy.
