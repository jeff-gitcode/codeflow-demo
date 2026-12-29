# User-Journey E2E Plan — Level B Phase 5 (Real Streamlit + Playwright + Allure)

- **Date:** 2026-12-28
- **Scope:** Level B Phase 5 (UI/dashboard + real browser E2E + Allure/screenshot/trace evidence) on top of the deterministic Level A gate.
- **Dashboard:** `ui/app.py` — Streamlit **CodeFlow Journey Verification Dashboard** at `http://127.0.0.1:8511/`
- **Start command:** `uv run streamlit run ui/app.py --server.headless true --server.port 8511 --server.address 127.0.0.1 --browser.gatherUsageStats false`
- **E2E command:** `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q`
- **Observed result:** `4 passed in 83.13s`
- **Report verification:** `uv run python scripts/generate_allure_report.py` then `uv run python scripts/verify_allure_report.py` — single-file report and HTTP directory report show `4 passed (100% of all tests)`; Playwright Trace Viewer opened from the trace attachment (`https://trace.playwright.dev/...`).
- **Preconditions:** `uv sync`; Chromium available for Playwright; no model/Ollama dependency for these deterministic journeys.

## E2E journeys and acceptance criteria

| ID | Journey | Dashboard controls / real subprocesses | Acceptance criteria (Given / When / Then) | Playwright test | Evidence |
|---|---|---|---|---|---|
| E2E-UJ-001 | Readiness: target probe + specs CLI | `Run target probe` → `scripts/probe_target.py`; `Run specs CLI` → `python -m codeflow_poc specs` | Given the real dashboard is running; when the user clicks Run target probe; then `target probe: PASSED (exit 0)` and `target probe: 3/3 checks passed` are visible; when the user clicks Run specs CLI on Evidence & specs; then `specs CLI: PASSED (exit 0)` and catalog counts `constraints: 8`, `architecture: 3` are visible | `tests/e2e/journeys/test_e2e_uj_001_readiness_real.py` | 3 PNG screenshots + Playwright trace; Allure result passed |
| E2E-UJ-002 | Deterministic workflow demos: happy + fault | `Run happy-path demo` → `python -m codeflow_poc demo`; `Run fault demo` → `python -m codeflow_poc demo --fault missing_test_evidence` | Given the dashboard is open; when happy-path demo is clicked; then `happy-path demo: PASSED (exit 0)`, `"status": "completed"`, and `acceptance:passed` are visible; when fault demo is clicked; then `fault-injected demo: PASSED (exit 0)`, `acceptance:missing_evidence`, and `run_evidence:missing_evidence` are visible | `tests/e2e/journeys/test_e2e_uj_002_workflow_demo_real.py` | 2 PNG screenshots + Playwright trace; Allure result passed |
| E2E-UJ-003 | Full deterministic gate + runs/metrics/evidence | `Run full deterministic gate` → `bash scripts/run_evals.sh`; Runs & metrics tab; Evidence & specs tab | Given the dashboard is open; when the full gate is clicked; then `full deterministic gate: PASSED (exit 0)`, `== all demo gates passed ==`, and scenario count 11 are visible; when Runs & metrics is opened; then `Run summary: total=11, passed=11, failed=0` and catalog summary `constraints=8, architecture=3, product=0, active=0, pending=11` are visible; when Evidence & specs is opened; then retained evidence files including `run_export.json` are visible | `tests/e2e/journeys/test_e2e_uj_003_gate_metrics_real.py` | 3 PNG screenshots + Playwright trace; Allure result passed |
| E2E-UJ-004 | Regression compare: faulted + reverted | Regression compare tab: `Compare baseline vs faulted` / `Compare baseline vs reverted` → `scripts/compare_runs.py` with real prepared exports | Given baseline/faulted/reverted exports exist; when baseline vs faulted is clicked; then `compare baseline vs faulted: PASSED (exit 1)`, `REGRESSION: 1 scenario(s) regressed`, and `S1` are visible; when baseline vs reverted is clicked; then `compare baseline vs reverted: PASSED (exit 0)` and `OK: no regression` are visible | `tests/e2e/journeys/test_e2e_uj_004_regression_compare_real.py` | 2 PNG screenshots + Playwright trace; Allure result passed |

## Evidence and artifact paths

- **Per-journey screenshots/traces (generated, ignored):** `results/journey-video/e2e-screenshots/e2e_uj_00*/...`
- **Allure result JSON/attachments (generated, ignored):** `results/journey-video/allure-results/`
- **Allure reports (generated, ignored):** `results/journey-video/allure-report/` (HTTP directory report) and `results/journey-video/allure-report-single.html` (standalone file:// report)
- **Committed verification screenshots:** `assets/screenshots/dashboard-overview.png`, `workflow-demo-fault.png`, `runs-and-metrics.png`, `regression-faulted-compare.png`, `allure-report-verification.png`, `allure-report-directory-verification.png`, `allure-trace-verification.png`

## Traceability

- Level A deterministic requirements/journeys: [`docs/test-matrix/traceability.md`](test-matrix/traceability.md)
- Level B E2E rows are appended to [`docs/test-matrix/traceability.md`](test-matrix/traceability.md) under "Real browser E2E journeys".
- UI/evidence implementation: `ui/app.py`, `src/codeflow_poc/evidence_tools.py`, `src/codeflow_poc/allure_evidence.py`, `scripts/generate_allure_report.py`, `scripts/verify_allure_report.py`.

## Scope and limits

- Real subprocesses and deterministic engine only; this phase does **not** add live model/Ollama calls or real LLM responses (Phase 7).
- Journey video/GIF evidence is recorded and verified in Phase 6; see [`docs/user-journey-video-evidence.md`](user-journey-video-evidence.md).
- The Allure trace viewer popup uses `https://trace.playwright.dev/` and requires network; the browser verification above was observed in this environment.
- Hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed offline/deterministic-gate/live-smoke; browser E2E was run locally only (hosted E2E **NOT VERIFIED**).
