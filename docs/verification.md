# Verification Matrix — CodeFlow Workflow POC

| Layer | Applicable? | Implementation | Observed verification |
|---|---|---|---|
| Unit/API tests | Yes | `tests/` (52 tests) | Pass as part of the 65-test run |
| Deterministic end-to-end scenarios | Yes | `evals/scenarios.py`, `evals/adapter.py`, `evals/test_e2e.py` | 11 scenarios + 1 negative control pass |
| Smoke | Yes | `evals/test_smoke.py` | 1 test passes |
| Target readiness probe | Yes | `scripts/probe_target.py` | 3/3 checks pass |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; final marker printed; 11/11 suite |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1`, reverted exit `0` |
| Live model/evaluator calibration + full multi-role live workflow (optional Phase 7+) | Yes (local Ollama) | `live_model.py`, `probe_live_model.py`, `run_live_workflow.py`, `evals/test_live.py`, `engine.py` (`execution_mode="live"`) | probe `4/4`; llama3.2:3b live reports for all five roles (workflow 5 role calls/12.16s, quality all passed; script 19.29s); qwen2.5:7b judge 6/6 (1.000); live tests `4 passed in 40.03s` direct / `45.28s` runner; cloud/other providers NOT VERIFIED |
| Promptfoo live role eval (optional local) | Yes (local Promptfoo + Ollama) | `evals/promptfoo/`, `scripts/run_promptfoo_eval.sh` | Promptfoo `0.128.0`; 5 passed/25 assertions/0 failures/0 errors; calibration 1 known-good pass + 4 known-bad failures; hosted Promptfoo CI NOT VERIFIED |
| Trajectory/component/conversational eval layers | Not applicable / out of scope | Optional live layer runs five role reports + binary judge; no trajectory/span/conversational evaluation target | NOT VERIFIED / NOT APPLICABLE |
| Real UI dashboard | Yes (Level B Phase 5) | `ui/app.py` Streamlit dashboard with real subprocess controls | Exercised by 4 real Playwright journeys |
| Real browser E2E | Yes (Level B Phase 5) | `tests/e2e/conftest.py` + 4 journeys | `4 passed in 83.13s` |
| Allure report/screenshots/traces | Yes (Level B Phase 5) | `allure_evidence.py`, `generate_allure_report.py`, `verify_allure_report.py` | final 5/5 passed (4 E2E + video); single/HTTP report verified; Trace Viewer opened |
| Video/GIF | Yes (Level B Phase 6) | `journey_video.py`, `journey_evidence_video.py` | 83.072s 1920×1080 H.264/AAC 12 captions; GIF 1280×720 4 fps 83.0s; verification all pass |
| Hosted CI | Yes | `.github/workflows/ci.yml` (offline, deterministic-gate, manual live-smoke) | prior `workflow_dispatch` run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed all 3 jobs; full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` + `deterministic-gate`, skipped `live-smoke` (manual dispatch only; hosted live-smoke for this commit NOT VERIFIED) |

Command-level evidence: [`docs/evidence.md`](evidence.md). Gate mapping: [`docs/gate-report.md`](gate-report.md).

## Final verification snapshot — Phase 8 + full live extension (2026-12-29)

| Layer | Final observed result |
|---|---|
| Offline deterministic tests | `65 passed, 8 deselected in 14.57s`; exit 0 |
| One-command gate | exit 0; `65 passed, 8 deselected in 11.89s`; probe 3/3; scenarios 11/11; `== all demo gates passed ==` |
| Regression compare | baseline 11/11; faulted 10/11 exit 1 (`S1` pass→fail); reverted 11/11 exit 0 |
| Real Playwright E2E | fresh `4 passed in 62.67s`; 4 Allure results passed |
| Allure report + trace viewer | final 5/5 passed (4 E2E + video); single-file 18,478,305 bytes; both single-file + HTTP reports verified; Trace Viewer opened |
| Journey video/GIF | 83.072s, 4,028,001 bytes, 1920×1080 H.264/AAC, 12 captions, 3 distinct frames, max volume -2.0 dB; GIF 1280×720 4 fps 83.0s/6,716,256 bytes |
| Optional live model layer + full workflow | probe `4/4` (role report 2.42s/814 chars; judge 6/6 accuracy 1.000; live workflow 5 role calls/12.16s, quality all passed); live tests `4 passed in 40.03s` direct / `45.28s` runner; `run_live_workflow.py` `completed` with 5 live calls/19.29s and quality all passed; final line `== all live model gates passed ==` |
| Optional Promptfoo eval | Promptfoo `0.128.0`; config valid; `5 passed (100%)`, 25 assertions, 0 failed/0 errors; calibration `1 passed / 4 failed` (expected known-bad), 0 errors; output `results/promptfoo/eval.json`; hosted Promptfoo CI NOT VERIFIED |
| From-scratch skill bundle | `sync_plugin_template.py --check` in sync; bundled starter dry-run `23 passed`, probe `3/3`, gate exit 0; skill-creator/Claude plugin validation passed |
| Markdown/docs validation | 90 files, 0 problems |
| Publication | `master` pushed to [https://github.com/jeff-gitcode/codeflow-demo](https://github.com/jeff-gitcode/codeflow-demo); commit `d7af360` pushed; prior hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed offline + deterministic-gate + live-smoke; full-live push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed offline + deterministic-gate, live-smoke skipped (NOT VERIFIED for this commit); no PRs |
