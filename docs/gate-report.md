# Gate Report — CodeFlow Workflow POC

| Gate | Criteria | Observed outcome | Status |
|---|---|---|---|
| Offline + scenario tests | `uv run pytest -q` exits `0` | `65 passed, 4 deselected in 11.59s` | PASS |
| Target probe | workflow assets, start gate, happy flow checks pass | `3/3 checks passed`; exit `0` | PASS |
| Deterministic scenario suite | 11/11 scenarios pass | 11/11 passed; exit `0` | PASS |
| One-command gate | exit `0`; final line exactly `== all demo gates passed ==` | exit `0`; exact final line observed; suite 11/11 | PASS |
| Regression faulted compare | exit `1` on regression | 1 regression (`S1`, `pass_to_fail`); exit `1` | PASS |
| Regression reverted compare | exit `0` with no regression | `OK: no regression`; exit `0` | PASS |
| Real UI dashboard | `ui/app.py` (Streamlit) reachable and exercised | 4 real E2E journeys exercised dashboard controls and views | PASS |
| Real Playwright E2E | `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` exits `0` | `4 passed in 83.13s` | PASS |
| Allure report + trace viewer | report generated and browser-verified; trace viewer opens | 5/5 results passed (4 E2E + video); single-file + HTTP report show 5 passed (100%); trace viewer opened | PASS |
| Journey video/GIF | 83.07s H.264/AAC video with captions + GIF verified; Allure video result | final MP4 83.072s 1920×1080, AAC mono 24k, 12 captions, 3 distinct frames, 4,030,223 bytes; GIF 1280×720 4 fps 83.0s 6,716,256 bytes; verification all pass | PASS |
| Hosted CI | only if executed | two-job workflow skeleton (offline + deterministic-gate) authored; no hosted run observed | NOT VERIFIED |

Commands and observed outputs are recorded in [`docs/evidence.md`](evidence.md).
