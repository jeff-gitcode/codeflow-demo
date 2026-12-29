# Verification Matrix — CodeFlow Workflow POC

| Layer | Applicable? | Implementation | Observed verification |
|---|---|---|---|
| Unit/API tests | Yes | `tests/` (52 tests) | Pass as part of the 65-test run |
| Deterministic end-to-end scenarios | Yes | `evals/scenarios.py`, `evals/adapter.py`, `evals/test_e2e.py` | 11 scenarios + 1 negative control pass |
| Smoke | Yes | `evals/test_smoke.py` | 1 test passes |
| Target readiness probe | Yes | `scripts/probe_target.py` | 3/3 checks pass |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; final marker printed; 11/11 suite |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1`, reverted exit `0` |
| Live model/evaluator calibration (optional Phase 7) | Yes (local Ollama) | `live_model.py`, `probe_live_model.py`, `evals/test_live.py` | probe `3/3`; llama3.2:3b role report 6.15s/1023 chars; qwen2.5:7b judge 6/6 (1.000); live tests `3 passed in 30.92s`; cloud/other providers NOT VERIFIED |
| Trajectory/component/conversational eval layers | Not applicable / out of scope | Optional live layer is role report + binary judge only; no real multi-role trace/span target | NOT VERIFIED / NOT APPLICABLE |
| Real UI dashboard | Yes (Level B Phase 5) | `ui/app.py` Streamlit dashboard with real subprocess controls | Exercised by 4 real Playwright journeys |
| Real browser E2E | Yes (Level B Phase 5) | `tests/e2e/conftest.py` + 4 journeys | `4 passed in 83.13s` |
| Allure report/screenshots/traces | Yes (Level B Phase 5) | `allure_evidence.py`, `generate_allure_report.py`, `verify_allure_report.py` | final 5/5 passed (4 E2E + video); single/HTTP report verified; Trace Viewer opened |
| Video/GIF | Yes (Level B Phase 6) | `journey_video.py`, `journey_evidence_video.py` | 83.072s 1920×1080 H.264/AAC 12 captions; GIF 1280×720 4 fps 83.0s; verification all pass |
| Hosted CI | Skeleton only | `.github/workflows/ci.yml` | **NOT VERIFIED** |

Command-level evidence: [`docs/evidence.md`](evidence.md). Gate mapping: [`docs/gate-report.md`](gate-report.md).
