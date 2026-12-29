# Evidence — CodeFlow Workflow POC

- **Specification:** linked CodeFlow product/workflow article (URL and article title intentionally omitted from this repository).
- **Retrieved:** 2026-12-28 (UTC); a source-host verification page blocked the direct fetch, and a mobile user-agent fetch returned the article HTML used for extraction.
- **Observed environment:** Linux/WSL2, Python 3.14.4, uv 0.11.7, pytest 9.2.0; optional local live layer Ollama 0.21.0.
- **Simulation boundary:** deterministic default POC; optional local Ollama live layer performs local model calls, but no cloud/network model provider calls, real file edits, or real Git commits are performed.
- **Phase 1 update (2026-12-28):** template pack and `starter/` moved to `template/`; unsupported `DEMO_MODE` rejected by config validation; unused `TargetOutput` contract removed; 60 tests now observed.
- **Phase 2 update (2026-12-28):** dedicated UJ-001–UJ-008 and acceptance-criteria docs plus test-matrix traceability added; README and system architecture expanded with scope/use/verification/module details. Markdown validation: 62 files, 0 problems. Gate rerun: 60 passed in 1.40s, probe 3/3, scenarios 11/11, exit 0.
- **Phase 3 update (2026-12-28):** added reusable prompt pack (`prompts/reuse-poc-template.md`, `generate-docs.md`, `generate-user-journey-e2e-plan.md`, `implement-user-journey-e2e-playwright.md`, `record-user-journey-video-evidence.md`) and plugin/skill bundle (`plugins/jeff-codeflow-poc-template/`, `.claude-plugin/marketplace.json`). Markdown validation: 71 files, 0 problems. `claude plugin validate .claude-plugin/marketplace.json --strict` and `claude plugin validate plugins/jeff-codeflow-poc-template --strict` passed; gate remained exit 0 (60 passed in 1.32s, probe 3/3, scenarios 11/11).
- **Phase 4 update (2026-12-28):** added retained small evidence snapshots under `results/retained/` (`run_export.json`, regression baseline/faulted/reverted JSONs, README); added `tests/test_docs.py` (2 tests) and `tests/test_manifests.py` (3 tests); expanded CI to `offline` + `deterministic-gate` jobs with run-export artifact upload. Markdown validation: 72 files, 0 problems. `uv run pytest -q`: 65 passed in 7.37s; gate: 65 passed in 8.11s, probe 3/3, scenarios 11/11, exit 0.
- **Phase 5 update (2026-12-28):** Level B Phase 5 implemented: Streamlit Journey Verification Dashboard (`ui/app.py`), 4 real Playwright browser journeys (`tests/e2e/`), Allure evidence writer/report scripts, browser report/trace verification, committed screenshots under `assets/screenshots/`. Observed: E2E `4 passed in 83.13s`; Allure results 4/4 passed; single-file + HTTP report browser-verified `4 passed (100% of all tests)`; Playwright Trace Viewer opened; Markdown validation 73 files, 0 problems; offline pytest `65 passed, 4 deselected in 11.59s`; gate exit 0 (65 passed, 4 deselected in 11.67s; probe 3/3; scenarios 11/11).
- **Phase 6 update (2026-12-28):** Level B Phase 6 implemented narrated/subtitled journey video + GIF pipeline. Observed: final MP4 83.072s, 1920x1080 H.264, AAC mono 24 kHz, max volume -2.0 dB, 12 captions (burned + SRT/VTT), 3 distinct sampled frames, 4,030,223 bytes; GIF 1280x720, 4 fps, 83.0s, 6,716,256 bytes silent; chapters dashboard 34.52s/allure 7.88s/gallery 11.24s; Allure final results 5/5 passed; single/HTTP reports + Trace Viewer verified 5/5. Markdown validation: 75 files, 0 problems.
- **Phase 7 update (2026-12-29):** optional local Ollama live model/eval layer added (`live_model.py`, `probe_live_model.py`, `run_live_evals.sh`, `evals/test_live.py`). Observed: probe `3/3 checks passed` (llama3.2:3b live role report 6.15s/1,023 chars; qwen2.5:7b judge calibration 6/6 accuracy 1.000); live tests `3 passed in 30.92s` (live runner `3 passed in 34.62s`, final line `== all live model gates passed ==`); default offline pytest `65 passed, 7 deselected in 13.92s`; gate exit 0 (65 passed, 7 deselected in 12.53s; probe 3/3; scenarios 11/11); `ollama ps` showed qwen2.5:7b 5.4 GB, 31%/69% CPU/GPU. Markdown validation: 76 files, 0 problems.
- **Phase 8 update (2026-12-29):** final verification rerun from the Phase 7 commit: `uv run pytest -q` → `65 passed, 7 deselected in 11.49s`; gate exit 0 (`65 passed, 7 deselected in 11.65s`, probe 3/3, scenarios 11/11, final line `== all demo gates passed ==`); regression baseline 11/11, faulted 10/11 exit 1, reverted 11/11 exit 0; fresh E2E `4 passed in 62.67s`; Allure final 5/5 passed (single-file 18,478,305 bytes), single/HTTP reports + Trace Viewer verified 5/5; video post-only 83.072s, 4,028,001 bytes, 12 captions, 3 distinct frames, max volume -2.0 dB, GIF 1280x720 4 fps 83.0s/6,716,256 bytes; live probe 3/3 (role report 5.52s/1023 chars; judge 6/6 accuracy 1.000), live tests `3 passed in 32.82s` (runner final line `== all live model gates passed ==`); Markdown 76 files, 0 problems. Publication status: local `master` commits published to https://github.com/jeff-gitcode/codeflow-demo; hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed offline, deterministic-gate, and live-smoke jobs.
- **Full multi-role live extension (2026-12-29, post-publication):** `WorkflowSession(execution_mode="live")` integrated with local Ollama for all five role nodes. `uv run python scripts/run_live_workflow.py --model llama3.2:3b` → `completed`; 5 live model calls; 19.29s total; 5 artifacts (1067/1133/746/905/1048 chars); quality `gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`; record `results/live-workflow.json`. Live runner probe `4/4` (role report 2.42s/814 chars; judge qwen2.5:7b 6/6 accuracy 1.000; live workflow completed, 5 role calls, 12.16s, quality all passed) and live tests `4 passed in 45.28s` (direct `4 passed in 40.03s`; final line `== all live model gates passed ==`). Default offline pytest `65 passed, 8 deselected in 14.57s`; collected `65/73`; gate exit 0 (`65 passed, 8 deselected in 11.89s`; probe 3/3; scenarios 11/11). Markdown validation: 75 files, 0 problems. Publication: commit `d7af360` pushed to `origin/master`; hosted push CI run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` and `deterministic-gate`; `live-smoke` skipped on push (manual dispatch only).
- **From-scratch skill bundle assets (2026-12-29):** bundled canonical `template/` (44 files) and `prompts/generate-system-architecture.md` into `plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/assets/`; added `scripts/sync_plugin_template.py` (`--check`) and bundle-sync assertions in `tests/test_manifests.py`. Observed: sync check in sync; bundled starter dry-run in `/tmp/codeflow-skill-dryrun`: offline `uv sync` exit 0, `23 passed`, probe `3/3`, gate exit 0 (`== all demo gates passed ==`); Markdown validation: 90 files, 0 problems.
- **Skill bundle extension (2026-12-29):** added `jeff-poc-from-scratch` skill and `/build-poc-from-scratch` command alongside the reuse/adaptation skill; `skill-creator` validation `Skill is valid!`; Claude plugin validation `passed` for marketplace and plugin; Markdown validation: 78 files, 0 problems.
- **Promptfoo eval extension (2026-12-29):** added `evals/promptfoo/` (config, Python provider, prompt, five role tests, calibration fixtures), `scripts/run_promptfoo_eval.sh`, and `docs/promptfoo-eval.md`. Observed with Promptfoo `0.128.0`, Node `24.22.3`, Ollama `0.21.0`, model `llama3.2:3b`: config valid; `5 passed (100%)`, 25 assertions, `0 failed`, `0 errors`; eval ID `eval-e5L-2026-12-29T10:29:23`; result `results/promptfoo/eval.json`. Calibration with `echo` provider: `1 passed` (known-good), `4 failed` (known-bad; expected), `0 errors`; exit `100` expected; result `results/promptfoo/calibration.json`. Markdown validation: 76 files, 0 problems. Hosted Promptfoo CI/other models NOT VERIFIED.

## Observed commands and results

| Check | Command | Observed result |
|---|---|---|
| Dependency sync | `uv sync` | Exit `0`; built package `codeflow-poc 0.1.0`; installed pytest and dependencies |
| Offline + scenario tests | `uv run pytest -q` | `65 passed, 8 deselected in 14.57s`; exit `0` |
| Collected test count | `uv run pytest --collect-only -q` | `73 tests collected` (65 offline: 12 e2e param/negative entries, 1 smoke, 52 unit/API tests; plus 4 Playwright E2E journeys + 4 live model tests, 8 deselected by default) |
| Target readiness probe | `uv run python scripts/probe_target.py` | `target probe: 3/3 checks passed`; exit `0` |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | Exit `0`; final line `== all demo gates passed ==` |
| Gate offline step | inside gate | `65 passed, 8 deselected in 11.89s` |
| Gate probe step | inside gate | `target probe: 3/3 checks passed` |
| Gate scenario step | inside gate | `11/11 passed`; export `results/final/run_export.json` |
| Regression exports | `uv run python scripts/prepare_regression_demo.py` | `baseline: 11/11 passed`, `faulted: 10/11 passed`, `reverted: 11/11 passed`; exit `0` |
| Faulted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 1 scenario(s) regressed (tolerance=0.05)` (`S1`, `pass_to_fail`); exit `1` |
| Reverted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)`; exit `0` |
| CLI demo | `uv run python -m codeflow_poc demo` | Exit `0`; `status=completed`; `quality=gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`; `artifacts=5`; `prompt_snapshots=5`; `events=30`; `token_usage=not_measured (deterministic simulator; no model calls)` |
| CLI specs | `uv run python -m codeflow_poc specs` | Exit `0`; `constraints=8`, `architecture=3`, `product=0`; `active=[]`; `pending_empty=11` |
| Real Playwright E2E | `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` | `4 passed in 83.13s`; exit `0`; 4 journey result JSONs + screenshots + Playwright traces |
| Allure report generation | `uv run python scripts/generate_allure_report.py` | final `allure results summary: {'total': 5, 'passed': 5, 'failed': 0, 'broken': 0, 'skipped': 0}`; directory report generated; single-file HTML 20,332,935 bytes; exit `0` |
| Journey evidence video/GIF | `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` (and `--post-only`) | 83.072s 1920x1080 H.264/AAC mono 24k, 12 captions, distinct frames 3, max volume -2.0 dB, 4,030,223 bytes; GIF 1280x720 4 fps 83.0s 6,716,256 bytes; exit `0` |
| Live model probe | `uv run python scripts/probe_live_model.py` | `live model probe: 4/4 checks passed`; role report llama3.2:3b 2.42s/814 chars; judge qwen2.5:7b 6/6 accuracy 1.000; live workflow completed, 5 role calls, 12.16s, quality all passed; exit `0`; record `results/live-model-probe.json` |
| Live model tests | `uv run pytest -m live evals/test_live.py -q` / `bash scripts/run_live_evals.sh` | `4 passed in 40.03s` direct; runner `4 passed in 45.28s`, final line `== all live model gates passed ==`; exit `0` |
| Full live workflow | `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | `completed`; 5 live model calls, 19.29s; 5 artifacts (chars 1067/1133/746/905/1048); quality all passed; exit `0`; record `results/live-workflow.json` |
| Promptfoo config validation | `"$PROMPTFOO_BIN" validate config -c evals/promptfoo/promptfooconfig.yaml` | `Configuration is valid.`; exit `0` |
| Promptfoo live role eval | `PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh` | Promptfoo `0.128.0`; `5 passed (100%)`, 25 assertions, `0 failed`, `0 errors`; eval ID `eval-e5L-2026-12-29T10:29:23`; exit `0`; record `results/promptfoo/eval.json` |
| Promptfoo assertion calibration | `"$PROMPTFOO_BIN" eval -c evals/promptfoo/calibration.yaml -o results/promptfoo/calibration.json --no-cache --no-share` | `1 passed`, `4 failed` (known-bad cases expected), `0 errors`; exit `100` expected; record `results/promptfoo/calibration.json` |
| Allure report/trace browser verification | `uv run python scripts/verify_allure_report.py` | single-file + HTTP directory reports show `5 passed (100% of all tests)`; Playwright Trace Viewer opened from trace attachment with real recorded actions; exit `0` |
| Hosted CI for full-live commit `d7af360` | GitHub Actions push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) | `offline` success; `deterministic-gate` success; `live-smoke` skipped (manual dispatch only) |

## Test inventory

| Test file | Tests | Focus |
|---|---:|---|
| `evals/test_e2e.py` | 12 | 11 deterministic scenarios + missing-test-evidence negative control |
| `evals/test_smoke.py` | 1 | Fast happy-path smoke check |
| `tests/test_engine.py` | 16 | Gates, rework, upstream return, Git authorization, skip, terminate, fault |
| `tests/test_workflows.py` | 5 | Role/workflow catalog, validation, read-only registry/copy |
| `tests/test_specs.py` | 7 | Catalog, approval/versioning, rejection, scope, product protection |
| `tests/test_quality.py` | 5 | Quality coverage, metrics, artifact diff, termination |
| `tests/test_compare.py` | 5 | Regression compare semantics |
| `tests/test_clarifications.py` | 2 | Requirement/clarification cards |
| `tests/test_cli.py` | 4 | CLI demo/fault/specs/usage |
| `tests/test_config.py` | 3 | Environment-driven settings |
| `tests/test_docs.py` | 2 | Markdown link/table/fence/placeholder validation and required docs |
| `tests/test_manifests.py` | 3 | Marketplace/plugin manifests and retained evidence snapshots |
| **Offline total** | 10 files | **65** |
| Real browser E2E (marker `e2e`, excluded from default offline run) | `tests/e2e/journeys/` 4 files | 4 |
| Live model tests (marker `live`, excluded from default offline run) | `evals/test_live.py` 1 file | 4 |
| **All collected** | 13 files | **73** (65 offline + 4 e2e + 4 live) |
| Promptfoo live role eval (separate CLI, not pytest-collected) | `evals/promptfoo/` 1 config + 5 live cases | 5 cases / 25 assertions |

## NOT VERIFIED / not applicable

- Hosted GitHub Actions run (prior revision): **VERIFIED PASS** — run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) completed with `offline` success, `deterministic-gate` success, and `live-smoke` success (manual `workflow_dispatch`).
- Hosted CI for full-live commit `d7af360`: push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) completed with `offline` success, `deterministic-gate` success, and `live-smoke` skipped.
- Cloud model/provider execution (Codex, Claude, GPT, DeepSeek, GLM, Kimi, Qwen), provider token/cost accounting, and real AI-generated code edits: **NOT VERIFIED** / out of scope; local Ollama full five-role live workflow is verified above.
- Desktop/mobile UI, shared workspace, notifications, scheduled tasks, completion hooks, update/migration, real Skills/MCP registry, real file writes/Git commits: out of scope.
- UI/browser E2E/report/video/GIF evidence layers: verified locally in Phases 5–6; hosted browser E2E/video jobs remain **NOT VERIFIED**.
- Hosted `live-smoke` for the full multi-role live extension (commit `d7af360`): **NOT VERIFIED**; push run 52496292016 passed `offline` + `deterministic-gate` but skipped `live-smoke` (manual dispatch only). Run 52445057269 passed `live-smoke` for the prior revision.
- Hosted Promptfoo CI, Promptfoo result sharing, other local role-report models, and semantic `llm-rubric` grading: **NOT VERIFIED**; Promptfoo results above are local (Promptfoo `0.128.0`, local Ollama `llama3.2:3b`).
