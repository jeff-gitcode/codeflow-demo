# Acceptance Criteria — UJ-007 Fault injection and regression comparison

## AC-007.1 — Faulted candidate is detected as regression

```text
Given baseline and faulted (missing_test_evidence) exports
When compare_runs.py compares them
Then it exits 1 and reports S1 pass_to_fail
```

## AC-007.2 — Reverted candidate is not a regression

```text
Given baseline and reverted exports
When compare_runs.py compares them
Then it exits 0 and reports no regression
```

## AC-007.3 — Missing evidence is visible in quality

```text
Given the missing-test-evidence fault
When quality coverage is evaluated
Then acceptance and run_evidence report missing_evidence rather than passed
```

## Evidence

Journey steps and test mapping: [`docs/user-journeys/UJ-007-fault-regression.md`](../user-journeys/UJ-007-fault-regression.md). Observed command outputs: [`docs/evidence.md`](../evidence.md), [`docs/gate-report.md`](../gate-report.md).
