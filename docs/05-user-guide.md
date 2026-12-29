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

Observed: `4 passed in 83.13s`; Allure reports verified `4 passed (100% of all tests)`; Playwright Trace Viewer opened from the trace attachment. See [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md).
