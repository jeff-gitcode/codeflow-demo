# UJ-004 — Rework through code-review rejection and integration-test upstream return

- **Requirement:** FR-04, FR-05, FR-06, FR-12
- **Actor:** Reviewer, test expert, and developer
- **Surface:** Python API, scenarios S3/S4/S8
- **Preconditions:** A started session reaches code review or integration test.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-004-rework-return.md`](../acceptance-criteria/UJ-004-rework-return.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Use scripted code-review rejection (`reject`, then `pass`). | Development runs twice and review runs twice; review decisions are `reject,pass`; development artifact gains feedback and attempt 2 content. |
| 2 | At integration test, call `return_upstream("delivery_closure", feedback)`. | Raises `GateError` because the allowed target is `development`. |
| 3 | Call `return_upstream("development", feedback)`. | Development/code-review/integration test rerun; integration decisions become `return_upstream,approve`; attempts preserved. |
| 4 | Compare development artifact versions 1 and 2. | Unified diff contains feedback and attempt-2 lines; invalid versions raise `ValueError`. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-004-rework-return.md`](../acceptance-criteria/UJ-004-rework-return.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_engine.py::test_reject_current_reruns_node_and_versions_artifact` | Reject rerun/versioning |
| `tests/test_engine.py::test_reject_current_requires_feedback` | Feedback required |
| `tests/test_engine.py::test_review_rejection_returns_to_development_and_preserves_attempts` | Review rejection/attempt preservation |
| `tests/test_engine.py::test_return_upstream_validates_target_and_tracks_attempts` | Upstream target validation/attempts |
| `tests/test_quality.py::test_metrics_summary_counts_rework_after_review_rejection` | Rework metrics |
| `tests/test_quality.py::test_artifact_diff_reports_changed_lines_and_validates_versions` | Artifact diff |
| `evals/test_e2e.py::test_scenario_passes[S3]` | Scenario S3 |
| `evals/test_e2e.py::test_scenario_passes[S4]` | Scenario S4 |
| `evals/test_e2e.py::test_scenario_passes[S8]` | Scenario S8 |

## Evidence

`docs/evidence.md`; scenario suite export; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
