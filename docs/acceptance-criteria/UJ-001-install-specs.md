# Acceptance Criteria — UJ-001 Install dependencies and inspect the default specification catalog

## AC-001.1 — Default catalog counts are visible

```text
Given the repository is synced with `uv sync`
When the operator runs `uv run python -m codeflow_poc specs`
Then the command exits 0 and reports 8 constraints, 3 architecture, and 0 product documents
```

## AC-001.2 — Empty specs are not loaded

```text
Given a freshly initialized specification catalog
When the operator inspects the CLI output and `SpecLibrary.active_specs()`
Then `active=[]` and the 11 default documents remain pending/empty
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-001-install-specs.md`](../user-journeys/UJ-001-install-specs.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
