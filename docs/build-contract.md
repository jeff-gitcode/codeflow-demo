# Build Contract — CodeFlow Workflow POC

- **Repository:** `codeflow-demo` (target root)
- **Source specification:** linked CodeFlow product/workflow article
- **POC type:** local deterministic CLI/API workflow simulator (article-inspired, not a real LLM/desktop product)
- **Evidence scope:** Level B approved: deterministic gate + real Streamlit dashboard + Playwright E2E + Allure report/screenshot/trace evidence (Phase 5 complete); video/GIF (Phase 6) and live model/eval layers (Phase 7) pending.
- **Reference-parity plan:** [gap analysis](gap-analysis-reference-parity.md) · [implementation plan](implementation-plan.md); D-01 Level B approved 2026-12-28 after Level A baseline; D-02 pack move to `template/` completed in Phase 1.

## Decision record

| Decision | Choice | Rationale / record |
|---|---|---|
| Language/runtime | Python `>=3.12`; verified `3.14.4`; `.python-version` = `3.14` | Reference template stack and verified local environment |
| Dependency manager | `uv` + `uv.lock` | Reproducible local installs |
| Runtime dependencies | Standard library only | Deterministic POC; no model/network dependency |
| Test framework | pytest dev dependency group | Offline unit/API/scenario tests; E2E uses pytest + Playwright marker `e2e` |
| UI/E2E/report dependencies | `streamlit>=1.69.0`, `playwright==1.66.1` dev deps | Real dashboard and browser E2E; runtime engine remains stdlib-only |
| Execution model | Deterministic in-memory workflow session | Real state machine behavior without pretending to call LLMs |
| Target runtime | `deterministic-simulator` | Explicitly labeled; no provider/model calls |
| Data/fixtures | Synthetic article-inspired requirement and JSON catalogs | No secrets/real PII |
| UI/E2E/report | Implemented (Phase 5) | Real Streamlit dashboard + 4 Playwright journeys + Allure/screenshot/trace evidence; deterministic Level A baseline remains |
| Video/GIF | Level B approved (Phase 6) | Implement narrated/subtitled walkthrough + GIF with observed media verification; deterministic gate remains |
| CI | `.github/workflows/ci.yml` skeleton | Hosted run **NOT VERIFIED** |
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

## Layers kept and omitted

- **Kept:** deterministic end-to-end scenarios, unit/API tests, target probe, one-command gate, local regression compare, docs/evidence, plus Phase 5 Streamlit dashboard, Playwright E2E, and Allure/report evidence.
- **Pending Level B workstreams:** video/GIF (Phase 6), live model/eval layers and probes (Phase 7); hosted CI execution remains **NOT VERIFIED**.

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
- **Not committed:** large media or unverified screenshots/exports; any future retained media requires explicit scope/decision and observed verification.

## Out-of-scope / pending layers (recorded)

- Level B Phase 6 pending: walkthrough video/GIF and narration pipeline.
- Level B Phase 7 pending: real model/LLM execution, provider-backed prompt/token accounting, trajectory/component/conversational eval layers.
- Desktop Electron app, mobile H5, shared workspace/multi-user hosting.
- Skills/MCP registry, scheduled tasks, notification hooks, update/migration.
- Real file writes and Git commits.
