# UJ-002 — Clarify a requirement and pass the explicit start gate

- **Requirement:** FR-01, FR-02
- **Actor:** Requester / human approver
- **Surface:** Python API (`WorkflowSession`) and deterministic scenario S2
- **Preconditions:** A new `WorkflowSession` with a requirement and target path.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-002-clarify-start.md`](../acceptance-criteria/UJ-002-clarify-start.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Create the session and inspect cards. | Five clarification cards are unresolved; a requirement card exposes plan, phasing, and size assessment. |
| 2 | Call `confirm_start(EXACT_START_CONFIRMATION)` before resolving cards. | Raises `GateError`; `start_confirmed` remains false and no node runs. |
| 3 | Resolve all cards (`accept_recommended_clarifications()` or custom answers). | All cards resolved; session state becomes `ready`. |
| 4 | Call `confirm_start("start now")` with a wrong phrase. | Raises `GateError`; session remains not started. |
| 5 | Call `confirm_start("确认启动 Super Agent")`. | `start_confirmed=true`; state becomes `waiting_confirmation` at `requirement_analysis`; human confirmation is required. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-002-clarify-start.md`](../acceptance-criteria/UJ-002-clarify-start.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_clarifications.py::test_build_clarification_cards_include_recommended_answers` | Card count/recommended options |
| `tests/test_clarifications.py::test_requirement_card_size_is_deterministic` | Requirement card plan/size |
| `tests/test_engine.py::test_initial_session_requires_clarifications_and_confirmation` | Initial blockers/state |
| `tests/test_engine.py::test_confirm_start_requires_resolved_clarifications` | Unresolved cards block start |
| `tests/test_engine.py::test_confirm_start_requires_exact_phrase` | Exact phrase required |
| `evals/test_e2e.py::test_scenario_passes[S2]` | Scenario S2 exact summary |
| `scripts/probe_target.py` | Target probe start_gate check |

## Evidence

`docs/evidence.md` (pytest, target probe, scenario suite); scenario S2; `docs/gate-report.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
