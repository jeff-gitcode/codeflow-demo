# UJ-005 — Choose the local Git authorization branch

- **Requirement:** FR-07, FR-11
- **Actor:** Human approver
- **Surface:** Python API, scenarios S1/S5, CLI `--authorization` option
- **Preconditions:** A session is waiting at `git_commit_authorization` after integration-test approval.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-005-git-authorization.md`](../acceptance-criteria/UJ-005-git-authorization.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Call `resolve_git_authorization("skip_commit")`. | Raises `GateError`; only `authorize_commit` and `verify_only` are allowed. |
| 2 | Call `resolve_git_authorization("verify_only")`. | Condition completes; choice recorded; `delivery_closure` waits for confirmation. |
| 3 | Approve `delivery_closure`. | Session completes; delivery artifact contains `Git authorization: verify_only`; quality all passed. |
| 4 | Repeat the flow with `authorize_commit`. | Choice is recorded; no real Git commit is executed in the POC. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-005-git-authorization.md`](../acceptance-criteria/UJ-005-git-authorization.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_engine.py::test_git_authorization_choices_and_validation` | Invalid choice + verify_only path |
| `tests/test_engine.py::test_happy_path_completes_with_evidence` | authorize_commit path |
| `evals/test_e2e.py::test_scenario_passes[S1]` | Scenario S1 |
| `evals/test_e2e.py::test_scenario_passes[S5]` | Scenario S5 |

## Evidence

`docs/evidence.md`; scenario suite export; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
