# UJ-007 — Run fault injection and regression comparison

- **Requirement:** FR-11 and the gate/regression contract
- **Actor:** Evaluator / maintainer
- **Surface:** `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py`, scenario suite
- **Preconditions:** Baseline scenario suite runs offline.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-007-fault-regression.md`](../acceptance-criteria/UJ-007-fault-regression.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Run baseline and faulted candidate exports. | Baseline is 11/11 passed; faulted (`missing_test_evidence`) is 10/11 with S1 failing. |
| 2 | Compare baseline vs faulted. | `compare_runs.py` exits `1`, reporting one `pass_to_fail` regression for S1. |
| 3 | Compare baseline vs reverted candidate. | `compare_runs.py` exits `0`, reporting no regression. |
| 4 | Run the negative-control test. | `evals/test_e2e.py::test_negative_control_missing_test_evidence_fails` passes by verifying the faulted S1 output mismatch. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-007-fault-regression.md`](../acceptance-criteria/UJ-007-fault-regression.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_compare.py::test_no_regression` | No regression case |
| `tests/test_compare.py::test_pass_to_fail_is_regression` | Pass-to-fail detection |
| `tests/test_compare.py::test_score_drop_over_tolerance_is_regression` | Tolerance detection |
| `tests/test_compare.py::test_score_drop_within_tolerance_is_not_regression` | Within tolerance |
| `tests/test_compare.py::test_missing_candidate_scenario_is_regression` | Missing scenario |
| `tests/test_engine.py::test_fault_missing_test_evidence_marks_quality_missing` | Quality missing evidence |
| `tests/test_engine.py::test_unknown_fault_raises` | Unknown fault rejected |
| `evals/test_e2e.py::test_negative_control_missing_test_evidence_fails` | Negative control |
| `scripts/prepare_regression_demo.py` | Regression exports |
| `scripts/compare_runs.py` | Regression exit codes |

## Evidence

`docs/evidence.md` regression rows; `docs/gate-report.md`; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
