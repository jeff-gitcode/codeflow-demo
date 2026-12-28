# UJ-008 — Skip a node at start and terminate a session safely

- **Requirement:** FR-08
- **Actor:** Requester / human approver
- **Surface:** Python API, scenarios S9/S10, CLI/engine
- **Preconditions:** A session starts with valid clarification answers; optional skip configuration.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-008-skip-terminate.md`](../acceptance-criteria/UJ-008-skip-terminate.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Start with `skip_nodes=("code_review",)` and complete remaining gates. | `code_review` status is `skipped`; workflow completes; quality all passed. |
| 2 | Try skipping an invalid node (for example `start`). | Raises `GateError`; session is not started. |
| 3 | From a waiting requirement-analysis session, call `terminate("POC stop requested")`. | Session state is `terminated`; current node is failed with decision `terminated`; `files_not_rolled_back=true`; artifacts remain preserved. |
| 4 | Call `terminate` again. | Raises `GateError` because session is already terminated. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-008-skip-terminate.md`](../acceptance-criteria/UJ-008-skip-terminate.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_engine.py::test_skip_node_marks_skipped_and_completes` | Skip path |
| `tests/test_engine.py::test_confirm_start_rejects_invalid_skip_nodes` | Invalid skip rejected |
| `tests/test_engine.py::test_terminate_marks_current_node_failed_and_preserves_artifacts` | Terminate behavior |
| `tests/test_quality.py::test_quality_coverage_after_termination_reports_gate_failed` | Terminated quality |
| `evals/test_e2e.py::test_scenario_passes[S9]` | Scenario S9 |
| `evals/test_e2e.py::test_scenario_passes[S10]` | Scenario S10 |

## Evidence

`docs/evidence.md`; scenario suite export; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
