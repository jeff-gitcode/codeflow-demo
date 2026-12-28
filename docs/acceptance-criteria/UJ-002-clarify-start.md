# Acceptance Criteria — UJ-002 Clarify a requirement and pass the explicit start gate

## AC-002.1 — Unresolved clarification blocks start

```text
Given a new session with unresolved clarification cards
When `confirm_start` is called with the exact phrase
Then `GateError` is raised and no workflow node executes
```

## AC-002.2 — Wrong start phrase blocks start

```text
Given all clarification cards are resolved
When `confirm_start` is called without the exact phrase `确认启动 Super Agent`
Then `GateError` is raised and `start_confirmed` stays false
```

## AC-002.3 — Exact phrase starts at the first human gate

```text
Given all clarification cards are resolved
When `confirm_start("确认启动 Super Agent")` is called
Then `requirement_analysis` enters `waiting_confirmation` and no auto-approval occurs
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-002-clarify-start.md`](../user-journeys/UJ-002-clarify-start.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
