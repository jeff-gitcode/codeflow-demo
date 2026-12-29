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
| Hosted CI | Yes | `.github/workflows/ci.yml` (offline, deterministic-gate, manual live-smoke) | `workflow_dispatch` run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed all 3 jobs |

Command-level evidence: [`docs/evidence.md`](evidence.md). Gate mapping: [`docs/gate-report.md`](gate-report.md).

## Final verification snapshot — Phase 8 (2026-12-29)

| Layer | Final observed result |
|---|---|
| Offline deterministic tests | `65 passed, 7 deselected in 11.49s`; exit 0 |
| One-command gate | exit 0; `65 passed, 7 deselected in 11.65s`; probe 3/3; scenarios 11/11; `== all demo gates passed ==` |
| Regression compare | baseline 11/11; faulted 10/11 exit 1 (`S1` pass→fail); reverted 11/11 exit 0 |
| Real Playwright E2E | fresh `4 passed in 62.67s`; 4 Allure results passed |
| Allure report + trace viewer | final 5/5 passed (4 E2E + video); single-file 18,478,305 bytes; both single-file + HTTP reports verified; Trace Viewer opened |
| Journey video/GIF | 83.072s, 4,028,001 bytes, 1920×1080 H.264/AAC, 12 captions, 3 distinct frames, max volume -2.0 dB; GIF 1280×720 4 fps 83.0s/6,716,256 bytes |
| Optional live model layer | probe 3/3 (role report 5.52s/1023 chars; judge 6/6 accuracy 1.000); live tests `3 passed in 32.82s`; final line `== all live model gates passed ==` |
| Markdown/docs validation | 76 files, 0 problems |
| Publication | `master` pushed to [https://github.com/jeff-gitcode/codeflow-demo](https://github.com/jeff-gitcode/codeflow-demo); hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed offline + deterministic-gate + live-smoke; no PRs |
