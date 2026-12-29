# 05 — User Guide

## CLI

```bash
# Article-inspired happy-path demo
uv run python -m codeflow_poc demo

# Verify-only Git authorization path
uv run python -m codeflow_poc demo --authorization verify_only

# Fault-injected demo (missing test evidence quality gap)
uv run python -m codeflow_poc demo --fault missing_test_evidence

# Inspect the default specification catalog
uv run python -m codeflow_poc specs
```

## Python API example

```python
from codeflow_poc.demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH, drive_happy_flow
from codeflow_poc.engine import WorkflowSession

session = WorkflowSession(
    EXAMPLE_REQUIREMENT,
    target_path=EXAMPLE_TARGET_PATH,
    session_id="guide-001",
)
drive_happy_flow(session)
print(session.state.value)  # completed
print(len(session.artifacts))  # 5
```

Human gates: do not call `approve_current()` / `resolve_git_authorization()` automatically unless modeling a human decision; use `reject_current()`, `return_upstream()`, or `terminate()` to demonstrate rework/stop paths. Formal specification changes require `SpecLibrary.propose_change(...)` then a named human `accept_change(..., reviewer="human")` or `reject_change(...)`.

## Web dashboard (Level B)

```bash
uv run streamlit run ui/app.py
```

The dashboard has four tabs: `Journey runner` (real probe/demo/suite/gate buttons), `Runs & metrics` (latest run export and spec catalog), `Evidence & specs` (specs CLI + retained snapshots), and `Regression compare` (prepare and compare baseline/faulted/reverted). Every control invokes a real local subprocess.

## Real browser E2E and Allure

```bash
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py
```

Observed: `4 passed in 83.13s`; Allure reports verified `5 passed (100% of all tests)` (4 E2E + video result); Playwright Trace Viewer opened from the trace attachment. See [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md).

## Journey video and GIF (Level B Phase 6)

```bash
uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
# re-use raw chapter clips: add --post-only
```

Observed: 83.072s 1920×1080 H.264 video with AAC mono 24 kHz narration, 12 captions (burned + SRT/VTT), 3/3 distinct sampled frames, max volume -2.0 dB; GIF `assets/journey-evidence-video.gif` 1280×720, 4 fps, 83.0s, silent. See [`docs/user-journey-video-evidence.md`](user-journey-video-evidence.md).

## Live model/eval layer (Level B Phase 7, optional)

```bash
uv run python scripts/probe_live_model.py
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
```

Requires local Ollama (`llama3.2:3b` for role report, `qwen2.5:7b` for calibrated judge) at `OLLAMA_URL` (default `http://127.0.0.1:11434`). Observed probe `3/3`, role report 6.15s/1023 chars, judge 6/6 accuracy 1.000, live tests `3 passed in 30.92s`. Marker-`live` tests are excluded from default offline pytest. See [`docs/live-model-probe.md`](live-model-probe.md).
