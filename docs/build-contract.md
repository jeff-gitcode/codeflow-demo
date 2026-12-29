# Build Contract — CodeFlow Workflow POC

- **Repository:** `codeflow-demo` (target root)
- **Source specification:** linked CodeFlow product/workflow article (URL and title intentionally omitted from this repository).
- **POC type:** local deterministic CLI/API workflow simulator (article-inspired, not a real LLM/desktop product)
- **Evidence scope:** Level B implemented: deterministic gate + real Streamlit dashboard + Playwright E2E + Allure report/screenshot/trace evidence (Phase 5) + narrated/subtitled journey video/GIF evidence (Phase 6) + optional local Ollama live model/judge layer and full five-role live workflow extension (Phase 7+) + optional local Promptfoo live role eval.
- **Reference-parity plan:** [gap analysis](gap-analysis-reference-parity.md) · [implementation plan](implementation-plan.md); D-01 Level B approved 2026-12-28 after Level A baseline; D-02 pack move to `template/` completed in Phase 1.

## Decision record

| Decision | Choice | Rationale / record |
|---|---|---|
| Language/runtime | Python `>=3.12`; verified `3.14.4`; `.python-version` = `3.14` | Reference template stack and verified local environment |
| Dependency manager | `uv` + `uv.lock` | Reproducible local installs |
| Runtime dependencies | Standard library only | Deterministic POC; no model/network dependency |
| Test framework | pytest dev dependency group | Offline unit/API/scenario tests; E2E uses pytest + Playwright marker `e2e` |
| UI/E2E/video dependencies | `streamlit>=1.69.0`, `playwright==1.66.1`, `edge-tts>=7.4.3`, `pillow>=13.0.0` dev deps; ffmpeg/ffprobe on PATH | Real dashboard, browser E2E, Allure reports, narrated video/GIF; runtime engine remains stdlib-only |
| Execution model | Deterministic in-memory workflow session | Real state machine behavior without pretending to call LLMs |
| Target runtime | `deterministic-simulator` | Explicitly labeled; no provider/model calls |
| Data/fixtures | Synthetic article-inspired requirement and JSON catalogs | No secrets/real PII |
| UI/E2E/report | Implemented (Phase 5) | Real Streamlit dashboard + 4 Playwright journeys + Allure/screenshot/trace evidence; deterministic Level A baseline remains |
| Video/GIF | Implemented (Phase 6) | Recorded 83.07s 1920x1080 H.264/AAC video with 12 captions, verified media, silent 1280x720 4 fps GIF, Allure video result; deterministic gate remains |
| Live model/eval layer + full live workflow | Implemented (Phase 7 + full multi-role extension, optional local) | Ollama `llama3.2:3b` live reports for all five roles via `WorkflowSession(execution_mode="live")` + `qwen2.5:7b` calibrated binary judge (6/6); probe 4/4; live tests 4 passed; full workflow completed with 5 live calls and quality all passed; deterministic gate default; no cloud keys |
| CI | `.github/workflows/ci.yml` — offline, deterministic-gate, optional manual live-smoke | Prior run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed all 3 jobs; full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed offline + deterministic-gate, live-smoke skipped on push |
| Git operations | Authorization decision recorded only; no real Git commit | POC simulation boundary |
| Spec scope matching | `*`/`**`, directory prefix, glob/exact path matching | Documented in `docs/input-requirements.md` |
| Reference-parity target (D-01) | Level B approved 2026-12-28: preserve Level A deterministic gate baseline and add UI/E2E/report/video/live-model layers in Phases 5–7 | Recorded as Level A first in Phase 0; user selected Level B after Phase 4; see `docs/gap-analysis-reference-parity.md` and `docs/implementation-plan.md` |
| Template pack location (D-02) | Moved `rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, and `starter/` into `template/`; links updated | Completed in Phase 1 |

## Command manifest

| Entry point | Purpose | Required behavior |
|---|---|---|
| `uv run pytest -q` | Offline tests + deterministic scenarios | Exit `0` only when all default tests pass; live/e2e markers excluded if added |
| `uv run python scripts/probe_target.py` | Target readiness probe | Exit `0` only when builtin workflow/roles, start gate, and one happy session pass |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | One-command gate | Exit `0` only on success; final line exactly `== all demo gates passed ==` |
| `uv run python scripts/run_suite.py --export <path>` | Run all scenarios and export JSON | Exit `0` only when all scenarios pass |
| `uv run python scripts/prepare_regression_demo.py` | Create regression exports | Writes baseline/faulted/reverted under `results/regression-demo/` |
| `uv run python scripts/compare_runs.py <baseline> <candidate>` | Regression compare | Exit `0` no regression; exit `1` on pass-to-fail/missing/score drop beyond `--tolerance` (default `0.05`) |
| `uv run python -m codeflow_poc demo` | Interactive-style deterministic demo output | Exits `0`; prints scenario trace/summary for the article-inspired example |
| `uv run streamlit run ui/app.py` | Real Streamlit Journey Verification Dashboard | Real local UI on port 8501/configured port; controls invoke real subprocesses and show outputs |
| `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` | Real Playwright E2E journeys | Exits `0` only when all browser journeys pass; attaches screenshots + Playwright traces to Allure results |
| `uv run python scripts/generate_allure_report.py` | Generate Allure directory + single-file reports | Produces report directory and standalone HTML; exits non-zero if results missing/failed |
| `uv run python scripts/verify_allure_report.py` | Browser-verify Allure reports and trace viewer | Verifies single-file + HTTP reports and opens Playwright Trace Viewer from trace attachment |
| `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` | Record/verify journey video + GIF | Records dashboard/Allure/gallery chapters, narrates/captions/muxes/verifies MP4+GIF, writes manifest/index/summary and Allure video result; `--post-only` reuses raw clips |
| `uv run python scripts/probe_live_model.py` | Optional local Ollama probe | Checks model availability, live role report, judge calibration, and full five-role live workflow; exits 0 only when all 4 checks pass; writes `results/live-model-probe.json` |
| `uv run pytest -m live evals/test_live.py -q` | Optional live model tests | Exits 0 only when live model availability/chat, judge calibration, role report, and full five-role workflow tests pass; excluded from default offline pytest |
| `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | Optional full five-role live workflow | Runs the five-role workflow with live local Ollama reports; exits 0 only when completed and all quality categories pass; writes `results/live-workflow.json` |
| `PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh` | Optional Promptfoo live role eval | Validates `evals/promptfoo/promptfooconfig.yaml`, runs five live role-report tests through the Python provider, requires 0 failures/errors, writes `results/promptfoo/eval.json`; requires separately installed Promptfoo CLI, Node >=22.22.0, and local Ollama |
| `bash scripts/run_live_evals.sh` | Optional live runner | Runs live probe + marker-live tests; prints `== all live model gates passed ==`; requires local Ollama |

## Layers kept and omitted

- **Kept:** deterministic end-to-end scenarios, unit/API tests, target probe, one-command gate, local regression compare, docs/evidence, Phase 5 Streamlit dashboard/Playwright E2E/Allure evidence, Phase 6 narrated/subtitled journey video + GIF, Phase 7 optional local Ollama live model/judge layer, the full five-role live workflow extension, and optional local Promptfoo live role eval.
- **Not verified / out of scope:** cloud model providers, provider token/cost accounting; hosted E2E/video jobs are local-only, hosted `live-smoke` for full-live commit `d7af360` was skipped on push (manual dispatch only; push run 52496292016 passed offline + deterministic-gate; run 52445057269 passed live-smoke for the prior revision), and hosted Promptfoo CI/other role-report models/semantic `llm-rubric` grading are NOT VERIFIED.

## Data contracts

| Artifact | Required fields |
|---|---|
| Scenario | `id`, `input`, `expected_output`, optional `expected_tools`, `requirement_ids`, `metadata` with `layer` |
| Run export | `run_id`, `timestamp`, `mode`, `fault`, `scenarios` (`id`, `passed`, `score`, `actual_output`, `expected_output`), `summary` |
| Session evidence | node states/attempts, artifact versions, prompt snapshots, event timeline, git authorization decision, termination warning |
| Quality coverage | `gate`, `artifact`, `acceptance`, `run_evidence` with `passed` / `failed` / `missing_evidence` / `not_evaluated` |

## Evidence retention policy

- **Committed:** source, tests, scenarios, configuration, lockfile, data catalogs, documentation, and small deliberate evidence excerpts explicitly recorded in docs.
- **Generated/ignored:** `.venv/`, caches, `.env`, and `results/*` outputs except `results/.gitkeep` per `.gitignore`.
- **Retained in repo (Phase 4):** small observed evidence snapshots under `results/retained/` (`run_export.json`, `regression-baseline.json`, `regression-faulted.json`, `regression-reverted.json`, `README.md`), with source commands and observed summaries documented there.
- **Generated/ignored:** full gate outputs under `results/final/` and regression runs under `results/regression-demo/` remain reproducible via the command manifest and ignored by Git.
- **Committed video/GIF evidence (Phase 6):** `assets/journey-evidence-video.gif` and `assets/screenshots/journey-video-poster.png`, plus updated Allure report/trace verification screenshots.
- **Generated/ignored video artifacts:** `results/journey-video/` (MP4, raw chapter WebMs, narration, SRT/VTT, manifest/index/summary, verification frames, Allure results/reports, per-chapter screenshots).
- **Generated/ignored live outputs:** `results/live-model-probe.json`, `results/live-workflow.json`, `results/promptfoo/eval.json`, and `results/promptfoo/calibration.json`; committed documentation: `docs/live-model-probe.md`, `docs/promptfoo-eval.md`, `scripts/probe_live_model.py`, `scripts/run_live_workflow.py`, `scripts/run_live_evals.sh`, `scripts/run_promptfoo_eval.sh`, `evals/test_live.py`, and `evals/promptfoo/`.
- **Not committed:** large media beyond the committed GIF/poster or unverified screenshots/exports; any future retained media requires explicit scope/decision and observed verification.

## Out-of-scope / pending layers (recorded)

- Optional local Ollama live layer implemented (Phase 7+) including full five-role live workflow, plus optional local Promptfoo live role eval; cloud model/provider calls, provider-backed token/cost accounting, role-specific model routing, hosted Promptfoo CI, and trajectory/component/conversational suites over real LLM traces remain out of scope / **NOT VERIFIED**.
- Desktop Electron app, mobile H5, shared workspace/multi-user hosting.
- Skills/MCP registry, scheduled tasks, notification hooks, update/migration.
- Real file writes and Git commits.
