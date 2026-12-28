# Acceptance Criteria — UJ-003 Complete the five-role delivery happy path

## AC-003.1 — Human confirmations gate the workflow

```text
Given a started session
When the workflow reaches requirement analysis, integration test, Git authorization, and delivery closure
Then each node waits for an explicit human action before continuing
```

## AC-003.2 — Happy path completes with evidence

```text
Given a requester and human approver complete the built-in workflow with `authorize_commit`
When the final delivery closure is approved
Then state is `completed`, 5 artifacts and 5 prompt snapshots exist, and all quality categories are `passed`
```

## AC-003.3 — CLI and scenario reflect observed state

```text
Given the demo/scenario runs
When `python -m codeflow_poc demo` and scenario S1 run
Then they exit 0 and report the completed flow with observed counts
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-003-happy-delivery.md`](../user-journeys/UJ-003-happy-delivery.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
