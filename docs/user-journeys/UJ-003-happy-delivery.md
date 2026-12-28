# UJ-003 — Complete the five-role delivery happy path

- **Requirement:** FR-03, FR-04, FR-05, FR-07, FR-11
- **Actor:** Requester and human approver
- **Surface:** CLI `python -m codeflow_poc demo`, Python API, scenario S1, one-command gate
- **Preconditions:** Clarification cards resolved; start confirmed with exact phrase.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-003-happy-delivery.md`](../acceptance-criteria/UJ-003-happy-delivery.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Approve `requirement_analysis`. | Development runs, code review passes, and `integration_test` waits for human confirmation. |
| 2 | Approve `integration_test`. | `git_commit_authorization` condition waits for a choice. |
| 3 | Resolve Git authorization with `authorize_commit`. | `delivery_closure` waits for human confirmation. |
| 4 | Approve `delivery_closure`. | Session state becomes `completed`; six workflow nodes are completed. |
| 5 | Inspect artifacts and evidence. | 5 artifacts, 5 prompt snapshots, 30 events; quality categories gate/artifact/acceptance/run_evidence all `passed`; authorization is `authorize_commit`; token usage is `not_measured`. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-003-happy-delivery.md`](../acceptance-criteria/UJ-003-happy-delivery.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_engine.py::test_happy_path_completes_with_evidence` | Happy path state/artifacts/quality |
| `tests/test_engine.py::test_approve_current_requires_waiting_role_node` | Approval gate precondition |
| `tests/test_quality.py::test_metrics_summary_happy_path` | Metrics and flow completion |
| `tests/test_cli.py::test_cli_demo_happy` | CLI demo output |
| `evals/test_e2e.py::test_scenario_passes[S1]` | Scenario S1 exact summary |
| `evals/test_smoke.py::test_smoke_happy_path` | Fast smoke check |
| `scripts/probe_target.py` | Target probe happy_flow check |

## Evidence

`docs/evidence.md` (59/60 test logs per phase, probe, gate, CLI demo); `docs/gate-report.md`; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
