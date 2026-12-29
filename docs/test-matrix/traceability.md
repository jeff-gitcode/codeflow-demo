# Requirement → Journey → Test → Evidence Traceability

- **Scope:** Level A deterministic POC + Level B Phase 5 local Streamlit dashboard/Playwright E2E/Allure evidence + Phase 6 narrated/subtitled journey video/GIF evidence + Phase 7 optional local Ollama live role reports (all five roles via `execution_mode="live"`), judge calibration, full multi-role live workflow, and optional local Promptfoo live role eval. Cloud providers/provider token accounting and hosted Promptfoo CI remain out of scope / NOT VERIFIED (see `docs/build-contract.md`).
- **Last updated:** 2026-12-29 (Phase 7+ full multi-role live extension).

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

## Real browser E2E journeys (Level B Phase 5)

Plan and detailed acceptance criteria: [`docs/user-journey-e2e-plan.md`](../user-journey-e2e-plan.md). Observed command: `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` → `4 passed in 83.13s`; Allure results 4/4 passed; reports browser-verified; Playwright Trace Viewer opened.

| E2E journey | Dashboard surface / real subprocesses | Playwright test | Evidence |
|---|---|---|---|
| E2E-UJ-001 readiness | Journey runner: Run target probe; Evidence & specs: Run specs CLI | `tests/e2e/journeys/test_e2e_uj_001_readiness_real.py::test_e2e_uj_001_readiness_and_specs_real` | 3 PNGs + Playwright trace + Allure passed |
| E2E-UJ-002 workflow demos | Journey runner: Run happy-path demo / Run fault demo | `tests/e2e/journeys/test_e2e_uj_002_workflow_demo_real.py::test_e2e_uj_002_happy_and_fault_demo_real` | 2 PNGs + Playwright trace + Allure passed |
| E2E-UJ-003 gate/metrics/evidence | Journey runner: Run full deterministic gate; Runs & metrics; Evidence & specs | `tests/e2e/journeys/test_e2e_uj_003_gate_metrics_real.py::test_e2e_uj_003_gate_and_metrics_real` | 3 PNGs + Playwright trace + Allure passed |
| E2E-UJ-004 regression compare | Regression compare: Compare baseline vs faulted / reverted | `tests/e2e/journeys/test_e2e_uj_004_regression_compare_real.py::test_e2e_uj_004_regression_compare_real` | 2 PNGs + Playwright trace + Allure passed |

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
| **Offline collected/observed** | 12 test files | **65** |
| Real browser E2E (marker `e2e`, excluded default offline run) | `tests/e2e/journeys/` 4 files | 4 |
| Live model tests (marker `live`, excluded default offline run) | `evals/test_live.py` 1 file | 4 |
| **All collected** | 13 test files | **73** (65 offline + 4 e2e + 4 live) |

## Verification commands and observed results

| Command | Observed result | Evidence |
|---|---|---|
| `uv run pytest -q` | `65 passed, 8 deselected in 14.57s`; exit 0 | `docs/evidence.md` |
| `uv run python scripts/probe_target.py` | `target probe: 3/3 checks passed`; exit 0 | `docs/evidence.md` |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | exit 0; `11/11` suite; final line `== all demo gates passed ==` | `docs/evidence.md`, `docs/gate-report.md` |
| `uv run python scripts/prepare_regression_demo.py` | baseline 11/11; faulted 10/11; reverted 11/11 | `docs/evidence.md` |
| Compare faulted / reverted | exit 1 (`S1 pass_to_fail`) / exit 0 (`OK: no regression`) | `docs/evidence.md` |
| `uv run python -m codeflow_poc demo` | completed; quality all passed; artifacts 5; prompt snapshots 5; events 30; token usage not measured | `docs/evidence.md` |
| `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` | `4 passed in 83.13s`; exit 0 | `docs/evidence.md`, `docs/user-journey-e2e-plan.md` |
| `uv run python scripts/generate_allure_report.py` + `verify_allure_report.py` | final 5/5 Allure results; single/HTTP report verified; trace viewer opened | `docs/evidence.md`, `assets/screenshots/` |
| `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` | 83.072s 1080p H.264/AAC video, 12 captions, GIF 1280×720 4 fps 83.0s; all verification checks pass | `docs/evidence.md`, `docs/user-journey-video-evidence.md`, `assets/journey-evidence-video.gif` |
| `uv run python scripts/probe_live_model.py` | `live model probe: 4/4 checks passed`; role report 2.42s/814 chars; judge qwen2.5:7b 6/6 accuracy 1.000; live workflow 5 role calls/12.16s, quality all passed | `docs/evidence.md`, `docs/live-model-probe.md` |
| `uv run pytest -m live evals/test_live.py -q` / `bash scripts/run_live_evals.sh` | `4 passed in 40.03s` direct; runner `4 passed in 45.28s`; final line `== all live model gates passed ==` | `docs/evidence.md`, `docs/live-model-probe.md` |
| `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | `completed`; 5 live calls, 19.29s; 5 artifacts; quality all passed; exit 0 | `docs/evidence.md`, `docs/live-model-probe.md` |
| `PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh` | Promptfoo `0.128.0`; `5 passed (100%)`, 25 assertions, `0 failed`, `0 errors`; calibration `1 passed / 4 failed` (expected known-bad); exit 0 | `docs/evidence.md`, `docs/promptfoo-eval.md` |

## Notes

- Level B Phase 5 UI/browser E2E/Allure evidence, Phase 6 journey video/GIF evidence, Phase 7 optional local Ollama live model/judge layer plus full five-role live workflow, and optional Promptfoo live role eval are implemented and verified above; cloud providers/provider token accounting and hosted Promptfoo CI remain out of scope / NOT VERIFIED.
- The `docs/user-journeys/` and `docs/acceptance-criteria/` files are the dedicated per-journey artifacts; `docs/system-architecture.md` Part III provides the architecture-level journey summaries.
- All evidence claims must remain observed results; unexecuted/out-of-scope items require `NOT VERIFIED`.
- Default `uv run pytest -q` excludes 8 marker tests (4 `e2e` browser journeys + 4 `live` model tests); run `-m e2e tests/e2e -q` or `-m live evals/test_live.py -q` explicitly.
- Small retained snapshot evidence: [`results/retained/README.md`](../../results/retained/README.md). CI jobs: `offline`, `deterministic-gate`, optional `live-smoke` (`.github/workflows/ci.yml`); prior hosted run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed all 3; full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed offline + deterministic-gate, live-smoke skipped (NOT VERIFIED for this commit); browser E2E hosted run NOT VERIFIED (local-only).
