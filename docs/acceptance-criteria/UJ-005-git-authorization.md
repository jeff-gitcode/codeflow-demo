# Acceptance Criteria — UJ-005 Choose the local Git authorization branch

## AC-005.1 — Only allowed Git choices are accepted

```text
Given the Git authorization condition is waiting
When a choice other than authorize_commit or verify_only is submitted
Then GateError is raised with no state transition
```

## AC-005.2 — Decision is recorded in delivery evidence

```text
Given verify_only is selected and delivery is approved
Then the delivery artifact contains "Git authorization: verify_only"
And quality coverage passes
```

## AC-005.3 — No real Git mutation occurs

```text
Given the authorization gate is resolved
When the workflow completes
Then only the recorded decision changes; no real commit is performed by the POC
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-005-git-authorization.md`](../user-journeys/UJ-005-git-authorization.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
