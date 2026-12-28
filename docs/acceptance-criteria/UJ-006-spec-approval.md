# Acceptance Criteria — UJ-006 Propose, review, and approve specifications

## AC-006.1 — AI proposal never directly overwrites an active specification

```text
Given a pending proposal for an inactive or active spec document
When propose_change returns
Then only a pending change exists and document content/version remain unchanged
```

## AC-006.2 — Human approval versions and activates a spec

```text
Given a pending change and a named human reviewer
When accept_change runs
Then the document becomes active with incremented version, history entry, and scope-filtered loading
```

## AC-006.3 — Product original text is protected

```text
Given an imported active product document
When a non-human/AI propose_change is attempted
Then PermissionError is raised and original content remains intact
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-006-spec-approval.md`](../user-journeys/UJ-006-spec-approval.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
