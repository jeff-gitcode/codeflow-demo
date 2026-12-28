# Requirement → Journey → Test → Evidence Traceability

- **Scope:** deterministic Level A POC (gate-only evidence); no UI/browser E2E/report/video/live-model layers are in scope (see `docs/build-contract.md` and `docs/gap-analysis-reference-parity.md`).
- **Last updated:** 2026-12-28 (Phase 2 documentation structure).

## Journey and acceptance matrix

| UJ | Requirements | Acceptance criteria | Scenarios | Unit/API tests | Probes / scripts | Evidence |
|---|---|---|---|---|---|---|
| [UJ-001 — Install/specs](../user-journeys/UJ-001-install-specs.md) | FR-09; setup | [AC-001.1–001.2](../acceptance-criteria/UJ-001-install-specs.md) | — | `tests/test_cli.py::test_cli_specs`; `tests/test_specs.py::test_default_catalog_counts_and_empty_specs_not_loaded`; `tests/test_config.py::test_default_settings` | `uv sync`; `python -m codeflow_poc specs` | `docs/evidence.md` CLI specs row |
| [UJ-002 — Clarify/start](../user-journeys/UJ-002-clarify-start.md) | FR-01, FR-02 | [AC-002.1–002.3](../acceptance-criteria/UJ-002-clarify-start.md) | S2 | `tests/test_clarifications.py` (2); `tests/test_engine.py::test_initial_session_requires_clarifications_and_confirmation`, `test_confirm_start_requires_resolved_clarifications`, `test_confirm_start_requires_exact_phrase` | `scripts/probe_target.py` (`start_gate`) | `docs/evidence.md`; scenario S2 |
| [UJ-003 — Happy delivery](../user-journeys/UJ-003-happy-delivery.md) | FR-03, FR-04, FR-05, FR-07, FR-11 | [AC-003.1–003.3](../acceptance-criteria/UJ-003-happy-delivery.md) | S1, smoke | `tests/test_engine.py::test_happy_path_completes_with_evidence`, `test_approve_current_requires_waiting_role_node`; `tests/test_quality.py::test_metrics_summary_happy_path`; `tests/test_cli.py::test_cli_demo_happy` | `scripts/probe_target.py` (`happy_flow`); CLI demo; gate | `docs/evidence.md`; `docs/gate-report.md` |
| [UJ-004 — Rework/return](../user-journeys/UJ-004-rework-return.md) | FR-04, FR-05, FR-06, FR-12 | [AC-004.1–004.3](../acceptance-criteria/UJ-004-rework-return.md) | S3, S4, S8 | `tests/test_engine.py` rework/return tests; `tests/test_quality.py::test_metrics_summary_counts_rework_after_review_rejection`, `test_artifact_diff_reports_changed_lines_and_validates_versions` | scenario suite; `artifact_diff` helper | `docs/evidence.md`; scenario S3/S4/S8 |
| [UJ-005 — Git authorization](../user-journeys/UJ-005-git-authorization.md) | FR-07, FR-11 | [AC-005.1–005.3](../acceptance-criteria/UJ-005-git-authorization.md) | S1, S5 | `tests/test_engine.py::test_git_authorization_choices_and_validation`, `test_happy_path_completes_with_evidence` | scenario suite; `python -m codeflow_poc demo --authorization` option | `docs/evidence.md`; scenario S1/S5 |
| [UJ-006 — Spec approval](../user-journeys/UJ-006-spec-approval.md) | FR-09, FR-10 | [AC-006.1–006.3](../acceptance-criteria/UJ-006-spec-approval.md) | S6, S7 | `tests/test_specs.py` (7 tests) | `python -m codeflow_poc specs`; `SpecLibrary` API | `docs/evidence.md`; scenario S6/S7 |
| [UJ-007 — Fault/regression](../user-journeys/UJ-007-fault-regression.md) | FR-11; gate/regression contract | [AC-007.1–007.3](../acceptance-criteria/UJ-007-fault-regression.md) | S1 negative control | `tests/test_compare.py` (5); `tests/test_engine.py::test_fault_missing_test_evidence_marks_quality_missing`, `test_unknown_fault_raises`; `evals/test_e2e.py::test_negative_control_missing_test_evidence_fails` | `scripts/prepare_regression_demo.py`; `scripts/compare_runs.py` | `docs/evidence.md` regression rows; `docs/gate-report.md` |
| [UJ-008 — Skip/terminate](../user-journeys/UJ-008-skip-terminate.md) | FR-08 | [AC-008.1–008.3](../acceptance-criteria/UJ-008-skip-terminate.md) | S9, S10 | `tests/test_engine.py::test_skip_node_marks_skipped_and_completes`, `test_confirm_start_rejects_invalid_skip_nodes`, `test_terminate_marks_current_node_failed_and_preserves_artifacts`; `tests/test_quality.py::test_quality_coverage_after_termination_reports_gate_failed` | scenario suite | `docs/evidence.md`; scenario S9/S10 |

## Requirement traceability (summary)

| Requirement | Primary journeys | Primary scenarios | Supporting tests |
|---|---|---|---|
| FR-01 clarification cards/requirement card | UJ-002 | S1, S2 | `tests/test_clarifications.py`; `tests/test_engine.py` |
| FR-02 explicit start gate | UJ-002 | S2 | `tests/test_engine.py::test_confirm_start_requires_resolved_clarifications`, `test_confirm_start_requires_exact_phrase` |
| FR-03 five roles/built-in workflow | UJ-003 | S1 | `tests/test_workflows.py`; target probe |
| FR-04 artifacts/snapshots/events/attempts | UJ-003, UJ-004 | S1, S3, S8 | `tests/test_engine.py`; `tests/test_quality.py` |
| FR-05 human confirmations | UJ-002, UJ-003, UJ-004 | S1, S2, S4 | `tests/test_engine.py` |
| FR-06 rework/return/attempt preservation | UJ-004 | S3, S4, S8 | `tests/test_engine.py`; `tests/test_quality.py` |
| FR-07 Git authorization condition | UJ-003, UJ-005 | S1, S5 | `tests/test_engine.py::test_git_authorization_choices_and_validation` |
| FR-08 skip/terminate | UJ-008 | S9, S10 | `tests/test_engine.py`; `tests/test_quality.py` |
| FR-09 spec catalog/scope/empty rules | UJ-001, UJ-006 | S6 | `tests/test_specs.py`; `tests/test_cli.py::test_cli_specs` |
| FR-10 spec approval/product protection | UJ-006 | S6, S7 | `tests/test_specs.py` |
| FR-11 quality coverage/metrics | UJ-003, UJ-005, UJ-007 | S1, S5, S10 | `tests/test_quality.py`; `tests/test_engine.py::test_fault_missing_test_evidence_marks_quality_missing` |
| FR-12 artifact diff | UJ-004 | S8 | `tests/test_quality.py::test_artifact_diff_reports_changed_lines_and_validates_versions` |
| FR-13 read-only workflow/copy | — (workspace/assets journey) | S11 | `tests/test_workflows.py::test_workflow_registry_copy_and_read_only_protection` |
| Gate/regression contract | UJ-003, UJ-007 | all | `scripts/run_evals.sh`; `scripts/compare_runs.py`; `tests/test_compare.py` |

## Test inventory (observed)

| Area | Files | Tests / entry points |
|---|---|---:|
| Unit/API tests | `tests/` 10 files | 52 |
| Deterministic scenarios | `evals/test_e2e.py` | 11 scenarios + 1 negative control |
| Smoke | `evals/test_smoke.py` | 1 |
| **Total collected/observed** | 12 test files | **65** |

## Verification commands and observed results

| Command | Observed result | Evidence |
|---|---|---|
| `uv run pytest -q` | `65 passed`; exit 0 | `docs/evidence.md` |
| `uv run python scripts/probe_target.py` | `target probe: 3/3 checks passed`; exit 0 | `docs/evidence.md` |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | exit 0; `11/11` suite; final line `== all demo gates passed ==` | `docs/evidence.md`, `docs/gate-report.md` |
| `uv run python scripts/prepare_regression_demo.py` | baseline 11/11; faulted 10/11; reverted 11/11 | `docs/evidence.md` |
| Compare faulted / reverted | exit 1 (`S1 pass_to_fail`) / exit 0 (`OK: no regression`) | `docs/evidence.md` |
| `uv run python -m codeflow_poc demo` | completed; quality all passed; artifacts 5; prompt snapshots 5; events 30; token usage not measured | `docs/evidence.md` |

## Notes

- UI/browser E2E/Allure/video/GIF and live model/evaluation layers are **not present** in Level A; they are tracked in `docs/gap-analysis-reference-parity.md` and `docs/implementation-plan.md` as conditional Level B work.
- The `docs/user-journeys/` and `docs/acceptance-criteria/` files are the dedicated per-journey artifacts; `docs/system-architecture.md` Part III provides the architecture-level journey summaries.
- All evidence claims must remain observed results; unexecuted/out-of-scope items require `NOT VERIFIED`.
- Small retained snapshot evidence: [`results/retained/README.md`](../../results/retained/README.md). CI jobs: `offline` and `deterministic-gate` (`.github/workflows/ci.yml`); hosted execution remains `NOT VERIFIED`.
