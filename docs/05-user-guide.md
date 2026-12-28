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
