# Acceptance Criteria — UJ-004 Rework through code-review rejection and integration-test upstream return

## AC-004.1 — Review rejection returns to development

```text
Given code review is scripted to reject its first attempt
When the review rejects
Then development reruns with preserved attempts and the review decisions are `reject,pass`
```

## AC-004.2 — Invalid upstream target is blocked

```text
Given integration test is waiting for human confirmation
When `return_upstream` targets a node other than `development`
Then `GateError` is raised and state is unchanged
```

## AC-004.3 — Version diff exposes rework evidence

```text
Given development has versions 1 and 2
When `artifact_diff` compares them
Then the diff contains feedback and attempt-2 lines; unknown versions raise `ValueError`
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-004-rework-return.md`](../user-journeys/UJ-004-rework-return.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
