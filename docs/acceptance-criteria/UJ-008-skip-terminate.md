# Acceptance Criteria — UJ-008 Skip node and terminate session

## AC-008.1 — Skipping a valid role node completes remaining workflow

```text
Given start confirmation with skip_nodes=("code_review",)
When the remaining gates are completed
Then review status is skipped, session is completed, and quality all passed
```

## AC-008.2 — Invalid skip requests are rejected

```text
Given start is being confirmed
When a non-role/start/end node is requested for skipping
Then GateError is raised and start_confirmed remains false
```

## AC-008.3 — Terminate records failure without rollback

```text
Given a session waits at a human gate
When terminate is called
Then state is terminated, current node is failed, files_not_rolled_back=true, and existing artifacts remain
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-008-skip-terminate.md`](../user-journeys/UJ-008-skip-terminate.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
