# 01 — Overview

CodeFlow Workflow POC is a deterministic, local Python implementation of the core delivery workflow described in the linked CodeFlow article:

- Requirement session with clarification cards and requirement card.
- Explicit human start gate (`确认启动 Super Agent`).
- Five built-in roles: Product Manager, Tech Expert, Review Expert, E2E Test Expert, Delivery Specialist.
- Built-in workflow with human confirmations, rework returns, Git authorization condition, and delivery closure.
- Specification library with human-approved changes, scope matching, empty-spec protection, and product-document preservation.
- Artifact versions, prompt snapshots, event timeline, quality coverage, metrics summary, and artifact diff.
- Deterministic tests, scenarios, target probe, one-command gate, and regression compare.
- **Level B Phase 5 (implemented):** real Streamlit Journey Verification Dashboard (`ui/app.py`), 4 Playwright browser journeys (`tests/e2e/`), Allure 3 reports/screenshots/traces, and browser/trace verification.
- **Level B Phase 6 (implemented):** narrated/subtitled journey evidence video (83.07s, 1920×1080 H.264/AAC, 12 captions) and GIF preview (1280×720, 4 fps), verified with ffprobe/frame/audio checks.
- **Level B Phase 7 (implemented optional local layer):** Ollama `llama3.2:3b` live role reports for all five roles via `WorkflowSession(execution_mode="live")` and `qwen2.5:7b` calibrated binary judge (6/6); probe 4/4, live tests 4 passed, full workflow completed with 5 live role calls and all quality checks passed; deterministic gate remains default. Cloud providers/provider token accounting remain out of scope / NOT VERIFIED.

The POC is intentionally **not** a full CodeFlow clone: it does not call real models, run a desktop/H5 UI, perform real file edits or Git commits, or implement shared workspaces/skills/MCP/scheduling/hooks. See [`docs/input-requirements.md`](input-requirements.md) for the full scope and `NOT VERIFIED` boundaries.
