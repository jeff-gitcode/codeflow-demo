# 11 — Quality Checklist

- [x] Source URL, retrieval method/date, scope, assumptions, and out-of-scope list recorded in `docs/input-requirements.md`.
- [x] Build contract, command manifest, decision record, and data contracts recorded in `docs/build-contract.md`.
- [x] Every FR-01–FR-13 maps to scenarios/tests/evidence in `docs/traceability.md`.
- [x] Five built-in roles and built-in workflow validate against each other (`tests/test_workflows.py`).
- [x] Start gate requires resolved clarifications and exact confirmation phrase (`tests/test_engine.py`).
- [x] Human confirmation, reject/rerun, upstream return, skip, Git authorization, and termination covered by tests/scenarios.
- [x] Spec library covers empty defaults, approval/rejection, version/history, scope matching, product doc protection.
- [x] Quality coverage distinguishes `passed`, `missing_evidence`, `not_evaluated`; missing evidence does not pretend to pass.
- [x] 65 tests pass; 11/11 scenarios pass; target probe 3/3; one-command gate exit 0 with exact marker.
- [x] Regression faulted compare exits 1; reverted compare exits 0.
- [x] Evidence and docs record observed commands/results and mark cloud providers, provider token accounting, and real file/Git operations NOT VERIFIED/out of scope.
- [x] Level B Phase 5: Streamlit dashboard, 4 real Playwright E2E journeys, Allure reports/screenshots/traces verified; 4 passed in 83.13s; report/trace browser verification passed.
- [x] Level B Phase 6: narrated/subtitled journey video (83.07s, 1920×1080 H.264/AAC, 12 captions) + GIF (1280×720, 4 fps, 83.0s) verified; Allure 5/5 report includes video result.
- [x] Level B Phase 7 + full multi-role live extension (optional local layer): Ollama llama3.2:3b live role reports for all five roles + qwen2.5:7b judge 6/6 calibration; probe 4/4; live tests 4 passed; full workflow completed with 5 live calls and quality all passed; deterministic gate remains 65 offline tests.
- [x] Optional Promptfoo eval: Python provider wraps the real live role-report path; Promptfoo `0.128.0` config valid; 5 passed/25 assertions/0 failures/0 errors; calibration 1 known-good pass + 4 known-bad failures on intended assertions; deterministic gate unaffected. Hosted Promptfoo CI NOT VERIFIED.
- [x] Hosted CI execution verified: prior run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed `offline`, `deterministic-gate`, and `live-smoke`; full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` and `deterministic-gate` (live-smoke skipped on push; NOT VERIFIED for this commit).
- [ ] Cloud model providers / provider-backed token accounting — out of scope / NOT VERIFIED.
