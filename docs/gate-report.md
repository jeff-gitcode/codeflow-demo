# Gate Report — CodeFlow Workflow POC

| Gate | Criteria | Observed outcome | Status |
|---|---|---|---|
| Offline + scenario tests | `uv run pytest -q` exits `0` | `65 passed, 8 deselected in 14.57s` | PASS |
| Target probe | workflow assets, start gate, happy flow checks pass | `3/3 checks passed`; exit `0` | PASS |
| Deterministic scenario suite | 11/11 scenarios pass | 11/11 passed; exit `0` | PASS |
| One-command gate | exit `0`; final line exactly `== all demo gates passed ==` | exit `0`; exact final line observed; suite 11/11 | PASS |
| Regression faulted compare | exit `1` on regression | 1 regression (`S1`, `pass_to_fail`); exit `1` | PASS |
| Regression reverted compare | exit `0` with no regression | `OK: no regression`; exit `0` | PASS |
| Real UI dashboard | `ui/app.py` (Streamlit) reachable and exercised | 4 real E2E journeys exercised dashboard controls and views | PASS |
| Real Playwright E2E | `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` exits `0` | `4 passed in 83.13s` | PASS |
| Allure report + trace viewer | report generated and browser-verified; trace viewer opens | 5/5 results passed (4 E2E + video); single-file + HTTP report show 5 passed (100%); trace viewer opened | PASS |
| Journey video/GIF | 83.07s H.264/AAC video with captions + GIF verified; Allure video result | final MP4 83.072s 1920×1080, AAC mono 24k, 12 captions, 3 distinct frames, 4,030,223 bytes; GIF 1280×720 4 fps 83.0s 6,716,256 bytes; verification all pass | PASS |
| Live model probe (optional local Ollama) | model availability + live role report + judge calibration + full multi-role workflow | `4/4 checks passed`; llama3.2:3b report 2.42s/814 chars; qwen2.5:7b judge 6/6 accuracy 1.000; live workflow 5 role calls/12.16s, quality all passed; exit 0 | PASS |
| Live model tests (optional) | `uv run pytest -m live evals/test_live.py -q` exits `0` | `4 passed in 40.03s` direct; runner `4 passed in 45.28s`; final line `== all live model gates passed ==` | PASS |
| Full multi-role live workflow (optional) | `uv run python scripts/run_live_workflow.py --model llama3.2:3b` completes with all quality categories passed | `completed`; 5 live calls, 19.29s; 5 artifacts; quality all passed; exit 0 | PASS |
| Promptfoo live role eval (optional local) | config validates; five role reports pass shared and role-specific assertions | Promptfoo `0.128.0`; `5 passed (100%)`, 25 assertions, `0 failed`, `0 errors`; calibration `1 passed / 4 failed` (expected known-bad); exit 0 | PASS |
| Hosted CI (prior revision) | only if executed | `workflow_dispatch` run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269): `offline` success, `deterministic-gate` success, `live-smoke` success | PASS |
| Hosted CI (full-live commit `d7af360`) | only if executed; live-smoke manual dispatch | push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016): `offline` success, `deterministic-gate` success, `live-smoke` skipped | PASS (offline/gate); live-smoke NOT VERIFIED |

Commands and observed outputs are recorded in [`docs/evidence.md`](evidence.md).
