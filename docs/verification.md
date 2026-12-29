# Verification Matrix — CodeFlow Workflow POC

| Layer | Applicable? | Implementation | Observed verification |
|---|---|---|---|
| Unit/API tests | Yes | `tests/` (52 tests) | Pass as part of the 65-test run |
| Deterministic end-to-end scenarios | Yes | `evals/scenarios.py`, `evals/adapter.py`, `evals/test_e2e.py` | 11 scenarios + 1 negative control pass |
| Smoke | Yes | `evals/test_smoke.py` | 1 test passes |
| Target readiness probe | Yes | `scripts/probe_target.py` | 3/3 checks pass |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; final marker printed; 11/11 suite |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1`, reverted exit `0` |
| Model/evaluator calibration | Pending (Level B Phase 7) | No LLM runtime in Phases 0–5; deterministic checks only | NOT VERIFIED / PENDING |
| Trajectory/component/conversational eval layers | Pending (Level B Phase 7) | No real LLM trace/span target yet | NOT VERIFIED / PENDING |
| Real UI dashboard | Yes (Level B Phase 5) | `ui/app.py` Streamlit dashboard with real subprocess controls | Exercised by 4 real Playwright journeys |
| Real browser E2E | Yes (Level B Phase 5) | `tests/e2e/conftest.py` + 4 journeys | `4 passed in 83.13s` |
| Allure report/screenshots/traces | Yes (Level B Phase 5) | `allure_evidence.py`, `generate_allure_report.py`, `verify_allure_report.py` | 4/4 passed; single/HTTP report verified; Trace Viewer opened |
| Video/GIF | Pending (Level B Phase 6) | Not implemented yet | NOT VERIFIED / PENDING |
| Hosted CI | Skeleton only | `.github/workflows/ci.yml` | **NOT VERIFIED** |

Command-level evidence: [`docs/evidence.md`](evidence.md). Gate mapping: [`docs/gate-report.md`](gate-report.md).
