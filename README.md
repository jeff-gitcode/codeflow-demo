# CodeFlow Workflow POC — Deterministic Local Demo

A local, deterministic proof-of-concept of the human-gated five-role delivery workflow described in the source specification:

- **Source specification:** linked CodeFlow product/workflow article (URL and article title intentionally omitted from this repository).
- **Repository:** [https://github.com/jeff-gitcode/codeflow-demo](https://github.com/jeff-gitcode/codeflow-demo)
- **Scope:** requirement clarification + explicit start gate + five-role workflow + rework/return/retry + Git authorization condition + specification approval/scope rules + artifact/evidence/quality metrics, implemented as a deterministic CLI/API simulator with an optional local Ollama live execution layer.
- **Simulation boundary:** deterministic mode makes no model calls and produces `deterministic-simulator` role artifacts; optional `execution_mode="live"` calls only the local Ollama runtime. No cloud provider calls, no real file edits or Git commits, and no desktop/mobile UI.

## Architecture

```mermaid
flowchart LR
    CLI["CLI: codeflow_poc"] --> Engine["WorkflowSession engine"]
    Scen["evals: scenarios + adapter"] --> Engine
    Scripts["scripts: probe / gate / regression"] --> Scen
    Engine --> Clar["Clarification cards + requirement card"]
    Engine --> Workflow["WorkflowDefinition + WorkflowRegistry"]
    Engine --> Roles["RoleDefinition catalog"]
    Engine --> Specs["SpecLibrary: approval + scope + product protection"]
    Engine --> Quality["Quality coverage + metrics + artifact diff"]
    Engine --> Evidence["Artifacts + prompt snapshots + event timeline"]
    Data["data/*.json"] --> Workflow
    Data --> Roles
    Data --> Specs
    Engine -.->|optional live mode| Live["live_model.py + run_live_workflow.py"]
    PFO["evals/promptfoo/ + run_promptfoo_eval.sh"] --> Live
    Live --> Ollama["Local Ollama (optional)"]
```

Built-in workflow path: requirement analysis (PM, human confirm) → development (Tech) → code review (Review; reject returns to development) → integration test (E2E, human confirm; reject returns to development) → local Git authorization condition (`authorize_commit` / `verify_only`) → delivery closure (Delivery, human confirm) → end.

Deep dive: [`docs/system-architecture.md`](docs/system-architecture.md).

## Status and verification

Observed locally on 2026-12-28/29 in WSL2 Linux with Python 3.14.4, uv 0.11.7, pytest 9.2.0:

| Gate / check | Observed result | Status |
|---|---|---|
| Offline + scenario tests (`uv run pytest -q`) | `65 passed, 8 deselected in 14.57s` | PASS |
| Scenario suite (`evals/` S1–S11 + negative control + smoke) | 11/11 scenarios; negative control fails S1 with fault; smoke passes | PASS |
| Target probe (`scripts/probe_target.py`) | `3/3 checks passed` | PASS |
| One-command gate (`scripts/run_evals.sh`) | exit `0`; final line `== all demo gates passed ==`; suite 11/11 | PASS |
| Regression compare | faulted `10/11` exit `1` (`S1` pass→fail); reverted `11/11` exit `0` | PASS |
| CLI demo (`python -m codeflow_poc demo`) | completed; quality all passed; 5 artifacts; 5 prompt snapshots; 30 events; token usage `not_measured` | PASS |
| Real UI dashboard (`ui/app.py`, Streamlit) | real controls exercised by 4 Playwright journeys | PASS |
| Real Playwright E2E (`JOURNEY_ALLURE_DIR=... uv run pytest -m e2e tests/e2e -q`) | `4 passed in 83.13s` | PASS |
| Allure 3 report + trace viewer | `5 passed (100% of all tests)` (4 E2E + 1 video result); single-file + HTTP reports verified; Playwright Trace Viewer opened | PASS |
| Journey evidence video + GIF | 83.07s 1920×1080 H.264 + AAC narration; 12 captions; GIF 1280×720, 4 fps, 83.0s, 6.7 MB | PASS |
| Hosted GitHub Actions CI | prior `workflow_dispatch` run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269): all 3 jobs success; full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016): `offline` + `deterministic-gate` success, `live-smoke` skipped (manual dispatch only) | PASS (offline/gate); live-smoke NOT VERIFIED for full-live commit |
| Live model probe, live tests + full multi-role workflow (optional local Ollama) | probe `4/4`; live tests `4 passed in 45.28s`; full 5-role live workflow completed (5 live calls, quality all passed); judge `qwen2.5:7b` 6/6 accuracy 1.000 | PASS |
| Promptfoo live role eval (optional local Ollama + Promptfoo) | Promptfoo `0.128.0`; `5 passed (100%)`, 25 assertions, `0 failed`/`0 errors`; assertion calibration `1 passed` (known-good) / `4 failed` (known-bad), `0 errors` | PASS |
| Cloud model providers/provider token accounting, real file/Git ops | out of scope / not implemented | NOT VERIFIED / NOT APPLICABLE |

Full commands/outputs: [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md).

**Final Phase 8 verification rerun (2026-12-29):** offline `65 passed, 7 deselected` (11.49s); gate exit 0 (probe 3/3, scenarios 11/11); regression faulted exit 1/reverted exit 0; fresh E2E `4 passed in 62.67s`; Allure 5/5 with browser/trace verification; video 83.072s/4,028,001 bytes/12 captions + GIF 83.0s; live probe 3/3 and live tests `3 passed in 32.82s`; Markdown 76 files, 0 problems. Published at https://github.com/jeff-gitcode/codeflow-demo (`master` pushed); hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed `offline`, `deterministic-gate`, and `live-smoke`.

**Full multi-role live extension (2026-12-29, post-publication):** `WorkflowSession(execution_mode="live")` now runs all five role nodes through local Ollama `llama3.2:3b` while preserving human gates, decisions, faults, and the deterministic default. `uv run python scripts/run_live_workflow.py --model llama3.2:3b` → `completed`; 5 live model calls; 19.29s total; 5 artifacts (1067/1133/746/905/1048 chars); quality `gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`. Live runner probe `4/4` (workflow 5 role calls/12.16s) and live tests `4 passed in 45.28s`; default offline pytest `65 passed, 8 deselected`; gate exit 0 (`65 passed, 8 deselected`, probe 3/3, scenarios 11/11). Commit `d7af360` pushed to `origin/master`; hosted push CI run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` and `deterministic-gate`; `live-smoke` was skipped on push (manual dispatch only), so hosted live-smoke for this commit remains **NOT VERIFIED**.

## Prerequisites

| Requirement | Verified / minimum | Notes |
|---|---|---|
| OS | WSL2/Linux verified | Other OS variants **NOT VERIFIED** |
| Python | 3.12+ required; 3.14.4 verified | `.python-version` = `3.14` |
| uv | 0.11.7 verified | `uv sync` creates `.venv` and installs dev deps |
| pytest | 9.2.0 | Installed via `[dependency-groups] dev` |
| Local model runtime (optional live layer) | Ollama 0.21.0; `llama3.2:3b` + `qwen2.5:7b` verified | Required only for marker-`live` tests, live probe, and the full live workflow; deterministic tests/gate need none; no cloud keys |
| Browser/report/video tooling | Playwright 1.66.1 + Chromium; Allure 3.34.1 CLI; ffmpeg/ffprobe; edge-tts 7.4.3; Pillow 13.0.0 | Verified locally; dev dependencies in `pyproject.toml`; edge-tts/Allure trace viewer need network |
| Promptfoo eval (optional live layer) | Promptfoo `0.128.0`; Node `24.22.3` (Promptfoo requires Node >=22.22.0) | External local CLI installed for the eval; not a Python dependency; `PROMPTFOO_BIN` or `promptfoo` on PATH; config and provider under `evals/promptfoo/` |

## Quick start

```bash
cd /mnt/d/dev/codeflow-demo
uv sync
uv run python -m codeflow_poc specs
uv run python -m codeflow_poc demo
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Level B UI / E2E / Allure evidence:

```bash
# Real Streamlit Journey Verification Dashboard
uv run streamlit run ui/app.py

# Real browser E2E journeys + Allure results
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py

# Journey evidence video + GIF (real browser chapters, narration, captions, verification)
uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
# Post-process only (reuse raw chapter clips): add --post-only

# Optional local live model probe + live tests (requires Ollama; excluded from offline pytest)
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py --model llama3.2:3b
uv run pytest -m live evals/test_live.py -q
# or combined runner:
bash scripts/run_live_evals.sh
# Optional Promptfoo eval (requires Promptfoo CLI; Node >=22.22.0):
PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh
```

Regression demo:

```bash
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
# exit 1 expected: S1 pass_to_fail
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
# exit 0 expected: no regression
```

Fault-injected demo:

```bash
uv run python -m codeflow_poc demo --fault missing_test_evidence
# quality shows acceptance:missing_evidence and run_evidence:missing_evidence
```

## CLI, Python API, and output contract

### CLI

`python -m codeflow_poc demo` prints JSON with `session_id`, `status`, `quality`, `git_authorization`, and `metrics`; flags are `--session-id`, `--fault` (for example `missing_test_evidence`), and `--authorization {authorize_commit,verify_only}`. `python -m codeflow_poc specs` prints `category_counts`, `active`, and `pending_empty`. Both return `0` on success; running with no subcommand prints help and returns `2`.

### Python API

```python
from codeflow_poc.demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH, drive_happy_flow
from codeflow_poc.engine import WorkflowSession
from codeflow_poc.quality import quality_coverage

session = WorkflowSession(
    EXAMPLE_REQUIREMENT,
    target_path=EXAMPLE_TARGET_PATH,
    session_id="python-api-demo",
)
drive_happy_flow(session)
assert session.state.value == "completed"
print(session.state.value, len(session.artifacts), len(session.prompt_snapshots), len(session.events))
# observed: completed 5 5 30
print([(item.category, item.status) for item in quality_coverage(session)])
# observed: [('gate', 'passed'), ('artifact', 'passed'), ('acceptance', 'passed'), ('run_evidence', 'passed')]
```

For local live reports, pass `execution_mode="live"` and optionally `live_model="llama3.2:3b"` to `WorkflowSession`; human confirmations remain explicit session calls. `scripts/run_live_workflow.py` demonstrates the complete five-role live path.

### Output contract

- `WorkflowSession` exposes `state` / `node_states`, versioned `artifacts` (`content`, `evidence_complete`), `prompt_snapshots` (`node_id`, `role_id`, `attempt`, `spec_ids`, `text`, optional `model` / `duration_s`), `events` (`seq`, `type`, `node_id`, `detail`), `git_authorization`, and termination flags.
- Default role definitions use `engine="deterministic-simulator"` and `metrics_summary` reports `token_usage = "not_measured (deterministic simulator; no model calls)"`. Live artifacts wrap the local model report with model/duration while keeping the same human-gate and quality contract.
- `quality_coverage` returns four categories (`gate`, `artifact`, `acceptance`, `run_evidence`) with explicit `passed` / `failed` / `missing_evidence` / `not_evaluated` statuses.
- `scripts/run_live_workflow.py` writes an ignored JSON record (`results/live-workflow.json`) with status, per-role calls/durations, artifact sizes, quality, and metrics; `scripts/probe_live_model.py` writes `results/live-model-probe.json`.
- No mode writes source files or performs real Git commits; `git_authorization` records the human choice only. See [system architecture](docs/system-architecture.md) for full contracts.

## Verification and CI

Observed locally:

- `uv run pytest -q` → `65 passed, 8 deselected in 14.57s` (exit 0)
- `uv run python scripts/probe_target.py` → `target probe: 3/3 checks passed` (exit 0)
- `RESULTS_DIR=results/final bash scripts/run_evals.sh` → gate exit 0, scenario suite `11/11`, final line `== all demo gates passed ==`
- `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` → `4 passed in 83.13s`
- `uv run python scripts/generate_allure_report.py` → Allure results `5/5 passed` after video result; directory + single-file reports generated
- `uv run python scripts/verify_allure_report.py` → single-file and HTTP reports show `5 passed (100% of all tests)`; Playwright Trace Viewer opens from the trace attachment
- `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` → 83.07s H.264/AAC video, 12 captions, GIF 1280×720 4 fps 83.0s, verification checks all pass
- `bash scripts/run_live_evals.sh` → live probe `4/4` (role report 2.42s/814 chars; judge `qwen2.5:7b` 6/6 accuracy 1.000; live workflow completed, 5 role calls, 12.16s, quality all passed); live tests `4 passed in 45.28s`; final line `== all live model gates passed ==`; exit 0
- `uv run pytest -m live evals/test_live.py -q` → `4 passed in 40.03s`; exit 0
- `uv run python scripts/run_live_workflow.py --model llama3.2:3b` → `completed`; 5 live calls, 19.29s; 5 artifacts; quality all passed; exit 0; record `results/live-workflow.json`
- `PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh` → Promptfoo `0.128.0`; `5 passed (100%)`, 25 assertions, `0 failed`, `0 errors`; eval ID `eval-e5L-2026-12-29T10:29:23`; exit 0; record `results/promptfoo/eval.json`; calibration `1 passed / 4 failed / 0 errors` (expected known-bad failures)
- Faulted regression compare → exit 1 (`S1 pass_to_fail`); reverted compare → exit 0

The CI workflow `.github/workflows/ci.yml` has two default jobs (`offline`: sync, pytest, target probe; `deterministic-gate`: one-command gate and upload of `results/final/run_export.json`) plus an optional `live-smoke` job triggered by manual `workflow_dispatch`. Hosted GitHub Actions run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed all three jobs for the prior revision: `offline` success, `deterministic-gate` success, and `live-smoke` success (Ollama install + pull `llama3.2:3b`/`qwen2.5:7b` + live probe + live tests). For full-live commit `d7af360`, push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` and `deterministic-gate`; `live-smoke` was skipped on push (manual dispatch only), so hosted live-smoke for that commit remains **NOT VERIFIED**. UI/E2E/Allure/video/live-model evidence was verified locally (Phases 5–7).

Evidence trail: [`docs/evidence.md`](docs/evidence.md) · [`docs/gate-report.md`](docs/gate-report.md) · [`docs/verification.md`](docs/verification.md) · [`docs/test-matrix/traceability.md`](docs/test-matrix/traceability.md).

## Web UI (Streamlit Journey Verification Dashboard)

`ui/app.py` is a real local dashboard over the deterministic POC: every button invokes a real local subprocess and displays the actual output; no mocked responses are used.

```bash
uv run streamlit run ui/app.py        # http://localhost:8501
```

- **Journey runner** — `Run target probe`, `Run happy-path demo`, `Run fault demo`, `Run scenario suite`, `Run full deterministic gate`.
- **Runs & metrics** — reads real `results/final/run_export.json` metrics/scenario rows and live `SpecLibrary` catalog counts.
- **Evidence & specs** — runs the specs CLI and lists retained evidence snapshots (`results/retained/`).
- **Regression compare** — prepares real exports and runs baseline-vs-faulted/reverted comparisons with observed exit codes.

![CodeFlow Journey Verification Dashboard](assets/screenshots/dashboard-overview.png)

The Playwright E2E fixture starts this dashboard on port `8511` (overridable with `JOURNEY_UI_PORT`) and drives the real UI (`tests/e2e/conftest.py`). Watch: [`workflow-demo-fault.png`](assets/screenshots/workflow-demo-fault.png), [`runs-and-metrics.png`](assets/screenshots/runs-and-metrics.png), [`regression-faulted-compare.png`](assets/screenshots/regression-faulted-compare.png).

## Real E2E, Allure 3 and evidence

```bash
# Real Playwright E2E journeys (4 tests; marker e2e is excluded from default offline pytest)
JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q
# Generate directory + standalone single-file Allure reports and browser-verify trace viewer
uv run python scripts/generate_allure_report.py
uv run python scripts/verify_allure_report.py
```

- **Observed:** 4 E2E tests `4 passed in 83.13s`; final Allure results `5/5 passed` (4 E2E + 1 journey-video result); single-file report (`file://`) and HTTP directory report both show `5 passed (100% of all tests)`; `Open Playwright Trace` viewer launched via `trace.playwright.dev` with real recorded actions.
- **Generated artifacts (ignored):** `results/journey-video/allure-results/`, `results/journey-video/allure-report/`, `results/journey-video/allure-report-single.html`, `results/journey-video/e2e-screenshots/`.
- **Local traces:** each E2E journey writes a trace under `results/journey-video/e2e-screenshots/`; open one with `uv run python -m playwright show-trace results/journey-video/e2e-screenshots/e2e_uj_001-playwright-trace.zip`.
- **Committed verification screenshots:** `assets/screenshots/allure-report-verification.png`, `allure-report-directory-verification.png`, `allure-trace-verification.png`.
- **Plan & AC:** [`docs/user-journey-e2e-plan.md`](docs/user-journey-e2e-plan.md); consolidated mapping in [`docs/test-matrix/traceability.md`](docs/test-matrix/traceability.md).

![Allure report verification](assets/screenshots/allure-report-verification.png)

![Playwright Trace Viewer verification](assets/screenshots/allure-trace-verification.png)

## Journey evidence video and GIF

Record the real dashboard, Allure tour, and evidence gallery chapters as a narrated/subtitled walkthrough, verify media properties, and regenerate the preview GIF:

```bash
uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
# reuse existing raw clips and redo narration/captions/mux/verification/GIF/report:
uv run python scripts/journey_evidence_video.py --post-only --min-duration 30
```

- **Observed final MP4 (generated/ignored):** `results/journey-video/journey-evidence-video.mp4` — **83.072 s**, 1920×1080 H.264, AAC mono 24 kHz, max volume -2.0 dB, 12 burned + SRT/VTT captions, 3/3 distinct sampled frames, 4,030,223 bytes.
- **Observed GIF (committed):** `assets/journey-evidence-video.gif` — 1280×720, 4 fps (`4/1`), 83.0 s, 6,716,256 bytes, silent.
- **Chapters:** dashboard 34.52 s (7 steps/screenshots), Allure report tour 7.88 s (3 steps/screenshots), evidence gallery 11.24 s (2 steps/screenshots); narration durations 48.87 s / 19.70 s / 14.46 s.
- **Artifacts:** manifest/index/summary at `results/journey-video/evidence-manifest.json`, `index.html`, `summary.md`; subtitles `journey-evidence.srt` / `.vtt`; Allure 5/5 with video result.
- **Pipeline options:** `--out-dir`, `--gif`, `--voice`, `--min-duration`, `--step-pause`, and `--post-only`; generated MP4/raw clips/narration/report artifacts stay ignored, while `assets/journey-evidence-video.gif` is the committed preview.
- **Detail & limits:** [`docs/user-journey-video-evidence.md`](docs/user-journey-video-evidence.md). Hosted CI is verified (run 52445057269); full re-record on another machine is **NOT VERIFIED**; edge-tts and `trace.playwright.dev` require network.

![Journey evidence video poster](assets/screenshots/journey-video-poster.png)

GIF preview: [`assets/journey-evidence-video.gif`](assets/journey-evidence-video.gif)

## Live model/judge layer and full multi-role live execution (Level B Phase 7+)

An optional local Ollama layer adds a real model-generated role report, a calibrated binary judge, and a full five-role live workflow without changing the deterministic default gate. `WorkflowSession(execution_mode="live")` sends all five role nodes to local Ollama; human-confirmation gates, decision logic, fault injection, and the deterministic default remain unchanged.

```bash
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py --model llama3.2:3b
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
# Optional Promptfoo eval (requires Promptfoo CLI):
PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh
```

- **Models (verified local Ollama 0.21.0):** `llama3.2:3b` for live role reports; `qwen2.5:7b` for the structured binary judge; 8 local models listed by `/api/tags`; no cloud keys.
- **Observed probe:** `live model probe: 4/4 checks passed` — role report `llama3.2:3b` 2.42s / 814 chars; judge calibration `qwen2.5:7b` **6/6** correct (accuracy 1.000); live multi-role workflow `completed`, 5 role calls, 12.16s, 5 artifacts, quality all passed; probe record `results/live-model-probe.json`.
- **Observed full workflow script:** `completed`; 5 live model calls; 19.29s total; artifact chars 1067/1133/746/905/1048; quality `gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`; record `results/live-workflow.json`.
- **Observed live tests:** `4 passed in 40.03s` direct; runner `4 passed in 45.28s`, final line `== all live model gates passed ==`.
- **Promptfoo eval:** optional local suite (`evals/promptfoo/`) wraps the real `run_live_role_report` path through a Python provider. Observed Promptfoo `0.128.0` config valid; `5 passed (100%)`, 25 assertions, `0 failed`/`0 errors`; assertion calibration `1 passed` (known-good) / `4 failed` (known-bad), `0 errors`; output `results/promptfoo/eval.json` and `results/promptfoo/calibration.json` (generated/ignored); not part of the default deterministic gate.
- **Behavior:** every role artifact wraps its live model report with node, attempt, requirement, feedback, loaded specs, model, and duration; `PromptSnapshot` records `model`/`duration_s` and emits `live_model_report_generated`; human gates still wait for approval.
- **Resource observation:** `ollama ps` showed `qwen2.5:7b` 5.4 GB, 31%/69% CPU/GPU, context 4096 while loaded; cloud provider calls and provider token accounting remain **NOT VERIFIED**.
- **Configuration:** `POC_LIVE_MODEL` (default `llama3.2:3b`), `POC_LIVE_JUDGE_MODEL` (default `qwen2.5:7b`), `OLLAMA_URL` (default `http://127.0.0.1:11434`).
- **Detail:** [`docs/live-model-probe.md`](docs/live-model-probe.md) · [`docs/promptfoo-eval.md`](docs/promptfoo-eval.md).

### Live model choice and measured speed

| Model | Role | Observed |
|---|---|---|
| `llama3.2:3b` | Live role reports for all five roles | Probe report 2.42s / 814 chars; live workflow 5 role calls in 12.16s (probe) and 19.29s (standalone script); quality all passed |
| `qwen2.5:7b` | Calibrated binary judge | 6/6 correct (accuracy 1.000); case durations 7.04/4.07/5.94/2.85/2.51/2.87s (earlier calibration run) |
| `llama3.2:3b` | Judge (rejected) | 5/6 in an earlier prototype; retained only for live role reports |

Other local models were not calibrated for role reporting; cloud providers/provider token accounting and hosted full-live smoke remain **NOT VERIFIED**.

## How it works

- `WorkflowSession` (`src/codeflow_poc/engine.py`) drives clarification, start gate, role/condition nodes, human approvals, reject/rerun, return-upstream, Git authorization, skip nodes, termination, artifact versions, prompt snapshots, and event timeline.
- `SpecLibrary` (`src/codeflow_poc/specs.py`) holds 8 default constraint docs + 3 default architecture docs as empty/pending (not loaded). AI proposals enter a pending change inbox; a named human accept updates content/version/scope; product docs preserve original text and block AI rewrites.
- `quality_coverage` (`src/codeflow_poc/quality.py`) reports `gate`, `artifact`, `acceptance`, `run_evidence` as `passed` / `failed` / `missing_evidence` / `not_evaluated`; `metrics_summary` includes deterministic counts and reports `token_usage = not_measured`.
- `evals/` drives the real engine through 11 deterministic scenarios and exact-output checks; `tests/` adds 52 unit/API tests; scripts add probe/gate/regression evidence; `evals/promptfoo/` wraps the live role-report path for optional Promptfoo evaluation.

### Scenarios

| ID | Focus | Expected highlight |
|---|---|---|
| S1 | Full happy path | completed; 6-node flow; 5 artifacts; 5 prompt snapshots; all quality passed |
| S2 | Clarification + start gate | unresolved and wrong phrase blocked; exact `确认启动 Super Agent` starts; first node waiting |
| S3 | Code review rejection | dev/review twice; decisions `reject,pass`; completed |
| S4 | Integration-test upstream return | dev/review/integration twice; integration decisions `return_upstream,approve` |
| S5 | Verify-only Git path | completed; `verify_only` in delivery artifact; quality all passed |
| S6 | Spec change approval | initial active 0; pending before accept; human accept v1; scope loaded/excluded |
| S7 | Product doc protection | product import active/original; AI rewrite blocked |
| S8 | Artifact diff | development v1→v2 diff contains feedback + attempt 2 |
| S9 | Termination | current node failed; artifacts preserved; files-not-rolled-back warning |
| S10 | Skip code review | skip recorded; workflow completes; quality all passed |
| S11 | Workflow asset copy | built-in read-only; editable copy; overwrite built-in blocked |

## When to use it (and when not)

Use this POC to evaluate or demonstrate a human-gated multi-role workflow, specification approval/scope rules, rework and return paths, quality evidence, deterministic regression, and an optional local model-backed live path. It fits local demos, template starters, and review artifacts.

Do not use it as a production workflow orchestrator, code generator, real Git/file automation layer, cloud model gateway, or browser-testing agent. Keep the deterministic gate for CI and treat live role reports as non-deterministic local evidence rather than a release gate.

## Scope and not-applicable layers

- **Decision (D-01, `docs/build-contract.md`):** **Level B approved** after completing the Level A deterministic baseline. Phases 5–7 are implemented: local Streamlit dashboard + Playwright E2E + Allure evidence, journey video/GIF, and an optional local Ollama live model/judge layer plus full five-role live workflow. No Level B phases are pending; hosted CI run 52445057269 is verified for the prior revision, and full-live commit `d7af360` push run 52496292016 passed `offline` + `deterministic-gate` (live-smoke skipped/NOT VERIFIED for that commit); cloud providers/token accounting remain **NOT VERIFIED**.
- **In scope (implemented):** deterministic CLI/API workflow engine, five-role workflow, human gates/rework/upstream returns/Git authorization, specification library approval/scope/product protection, quality metrics/diff, scenarios/unit tests, target probe, gate, regression compare, docs/evidence, real dashboard, browser E2E, Allure evidence, narrated/subtitled journey video + GIF, optional local model role report + calibrated binary judge, and full five-role live workflow (`execution_mode="live"`).
- **Out of scope / NOT VERIFIED:** cloud model provider calls and token/cost accounting, desktop Electron/mobile H5/shared workspaces, notifications, scheduled tasks, completion hooks, Skills/MCP registry, real file writes/Git commits.
- **Reference-only evidence layers intentionally omitted (NOT VERIFIED / not applicable):** Gradio second UI, Grafana/Prometheus metrics exporter, Arize Phoenix/OpenTelemetry LLM observability, GitHub Pages Allure publishing, cross-browser smoke and visual-regression baselines, coverage threshold gate, and LLM-driven browser-agent acceptance tests.
- Scope decisions and phases are recorded in [`docs/build-contract.md`](docs/build-contract.md), [`docs/gap-analysis-reference-parity.md`](docs/gap-analysis-reference-parity.md), and [`docs/implementation-plan.md`](docs/implementation-plan.md).

## Use this template for your own POC

This repository is deterministic and example-domain-oriented, but its workflow engine, specification rules, scenario/evidence layout, and verification harness are reusable:

1. Start with [`template/poc-build-prompt.md`](template/poc-build-prompt.md) and a linked specification URL/path.
2. Follow [`template/rebuild-from-scratch.md`](template/rebuild-from-scratch.md) for phases, contracts, and exit gates.
3. Use [`template/template-adoption-guide.md`](template/template-adoption-guide.md) to select applicable layers and map the adapter/seams.
4. Copy/adapt [`template/starter/`](template/starter/) into the target repository; replace the sample domain and fixtures.
5. Generate/update architecture docs with [`prompts/generate-system-architecture.md`](prompts/generate-system-architecture.md) and `jeff-explore-code-skill`.
6. Keep the evidence rules: observed results only, `NOT VERIFIED` gaps explicit, deterministic gate and regression compare required.

### Adaptation points

- **Roles:** edit `data/roles.json`; keep role IDs referenced by the workflow aligned.
- **Workflow:** edit `data/workflow_general_ai_team.json`; `WorkflowDefinition.validate` checks node/edge/role references.
- **Specifications:** edit `data/spec_catalog.json` for default constraint/architecture docs; approval, versioning, scope, and product protection live in `specs.py`.
- **Scenarios and checks:** add cases in `evals/scenarios.py`, expected outputs in `evals/adapter.py` / `evals/checks.py`, and negative controls in `evals/test_e2e.py`.
- **Faults:** add opt-in fault names in `src/codeflow_poc/faults.py` with tests proving the intended check fails.
- **UI/evidence:** adapt `ui/app.py`, `tests/e2e/`, and `scripts/journey_evidence_video.py` selectors/steps to your real UI; keep generated outputs ignored and commit only small verified assets.
- **Live mode:** keep local-only model configuration in `config.py` / `.env.example`; preserve human gates, decision/fault logic, quality checks, and the deterministic default.

Current reference-parity scope and pending work are tracked in [`docs/gap-analysis-reference-parity.md`](docs/gap-analysis-reference-parity.md) and [`docs/implementation-plan.md`](docs/implementation-plan.md).

**Reusable prompt pack:** [Reuse POC template](prompts/reuse-poc-template.md) · [Generate training docs 01–11](prompts/generate-docs.md) · [Generate system architecture](prompts/generate-system-architecture.md) · [Plan UJ/AC/E2E](prompts/generate-user-journey-e2e-plan.md) · [Implement Playwright E2E](prompts/implement-user-journey-e2e-playwright.md) · [Record journey video/GIF](prompts/record-user-journey-video-evidence.md)

**Shareable plugin/skill bundle:** [plugins/jeff-codeflow-poc-template](plugins/jeff-codeflow-poc-template/README.md) — marketplace manifest at `.claude-plugin/marketplace.json`, reusable `jeff-poc-from-scratch` skill + `/build-poc-from-scratch` command for new POCs, and `jeff-codeflow-poc-template` skill + `/reuse-poc-template` command for reuse/adaptation. The bundle contains instructions/manifests only; it does not install dependencies or models.

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `DEMO_MODE` | `deterministic` | Deterministic-only; any other value is rejected by `config._validated_mode` |
| `RESULTS_DIR` | `results` | Output directory used by gate/export tooling |
| `POC_DATA_DIR` | `data` | Directory for `roles.json`, workflow JSON, `spec_catalog.json` |
| `POC_LIVE_MODEL` | `llama3.2:3b` | Local Ollama model for optional live role reports (all five roles in the live workflow) |
| `POC_LIVE_JUDGE_MODEL` | `qwen2.5:7b` | Local Ollama model for the calibrated binary judge |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama HTTP endpoint |

CLI entry points: `python -m codeflow_poc demo [--session-id ID] [--fault NAME] [--authorization authorize_commit|verify_only]` and `python -m codeflow_poc specs`.

## Repository layout

```text
codeflow-demo/
  README.md
  pyproject.toml / uv.lock / .python-version / .env.example
  .github/workflows/ci.yml          # offline + deterministic-gate + manual live-smoke; hosted run passed
  data/
    roles.json
    workflow_general_ai_team.json
    spec_catalog.json
  src/codeflow_poc/
    engine.py  workflows.py  clarifications.py  specs.py
    quality.py  faults.py  compare.py  demo.py  cli.py  config.py
    allure_evidence.py  evidence_tools.py  journey_video.py  live_model.py
  ui/app.py                         # real Streamlit Journey Verification Dashboard
  evals/                            # scenarios S1-S11, adapter, checks, runner, live tests
    promptfoo/                      # optional Promptfoo config, Python provider, tests, calibration
  tests/                            # 52 unit/API tests
  tests/e2e/                        # 4 real Playwright journeys + Streamlit fixture
  scripts/                          # probe, gate, suite export, regression prep/compare
    generate_allure_report.py  verify_allure_report.py  journey_evidence_video.py
    probe_live_model.py  run_live_workflow.py  run_live_evals.sh  run_promptfoo_eval.sh
  assets/screenshots/               # committed UI/report/trace/video verification screenshots
  assets/journey-evidence-video.gif # committed silent 1280x720 4 fps walkthrough preview
  docs/                             # requirements, build contract, evidence, training, architecture
    user-journeys/                  # UJ-001 through UJ-008
    acceptance-criteria/            # AC files paired with journey docs
    test-matrix/traceability.md     # requirement → journey → test → evidence
    user-journey-e2e-plan.md        # Level B E2E journeys / acceptance / evidence
    user-journey-video-evidence.md  # Level B video/GIF chapters, media verification, limits
    live-model-probe.md             # optional local Ollama probe/calibration evidence
    promptfoo-eval.md               # optional Promptfoo live role eval and calibration evidence
    system-architecture.md
  prompts/                          # reusable prompts (reuse, docs, E2E plan/Playwright, video, architecture)
    generate-system-architecture.md
    reuse-poc-template.md
    generate-docs.md
    generate-user-journey-e2e-plan.md
    implement-user-journey-e2e-playwright.md
    record-user-journey-video-evidence.md
  .claude-plugin/marketplace.json   # plugin marketplace manifest
  plugins/jeff-codeflow-poc-template/ # shareable skill/plugin bundle
  results/retained/                 # small committed evidence snapshots (run export + regression JSONs)
  template/                         # reusable template pack
    rebuild-from-scratch.md
    template-adoption-guide.md
    poc-build-prompt.md
    starter/                        # reusable minimal deterministic starter skeleton
```

## Limits, risks, and NOT VERIFIED items

- Optional local Ollama layer verified (llama3.2:3b live reports for all five roles, qwen2.5:7b 6/6 judge calibration, and full five-role live workflow); cloud model/provider calls (Codex/Claude/OpenAI/DeepSeek/GLM/Kimi/Qwen), provider token/cost accounting, real file writes/Git commits, and AI-generated code edits remain out of scope / **NOT VERIFIED**.
- Live role reports are non-deterministic and currently use one local model for all five roles; no role-specific routing or provider token accounting is implemented. Hosted live-smoke for full-live commit `d7af360` was skipped on push (**NOT VERIFIED**).
- Promptfoo eval is optional/local and requires Node >=22.22.0 plus Promptfoo `0.128.0` installed outside `pyproject.toml`; hosted Promptfoo CI, other models, and semantic `llm-rubric` grading remain **NOT VERIFIED**.
- Desktop Electron app, mobile H5, shared workspaces, notifications, scheduled tasks, completion hooks, update/migration, real Skills/MCP registry/tool execution, DORA/eval dashboards are out of scope.
- Real file edits and real Git commits/rollback are out of scope.
- Journey video/GIF evidence was recorded and verified locally (83.07s MP4, 12 captions, GIF 1280×720 4 fps); hosted CI is verified (runs `52445057269`, `52496292016` offline/gate), full re-record on another machine is **NOT VERIFIED**.
- edge-tts narration and the Playwright Trace Viewer popup use network (`trace.playwright.dev`); both were verified locally in this environment.
- POC state is in-memory; no persistence layer.
- GitHub remote `origin` is configured at https://github.com/jeff-gitcode/codeflow-demo; `master` is pushed and tracking `origin/master`; no PRs created.
- Local Ollama is required only for live probe/tests/workflow; the optional hosted live-smoke job passed in run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269).

## Training docs and lessons learned

- Step-by-step training docs: [01 Overview](docs/01-overview.md) · [02 Prerequisites](docs/02-prerequisites.md) · [03 Architecture](docs/03-architecture.md) · [04 Installation](docs/04-installation.md) · [05 User guide](docs/05-user-guide.md) · [06 Demo scenarios](docs/06-demo-scenarios.md) · [07 Hands-on labs](docs/07-hands-on-labs.md) · [08 Verification](docs/08-verification.md) · [09 Troubleshooting](docs/09-troubleshooting.md) · [10 FAQ](docs/10-faq.md) · [11 Quality checklist](docs/11-quality-checklist.md)
- [Lessons learned](docs/lessons-learned.md) · [Experience notes](docs/experience.md) · [Demo runbook](docs/demo-runbook.md)

## Documentation index

- [Input requirements](docs/input-requirements.md) · [Build contract](docs/build-contract.md) · [Traceability](docs/traceability.md)

- Planning: [Reference-parity gap analysis](docs/gap-analysis-reference-parity.md) · [Implementation plan](docs/implementation-plan.md)
- Journeys & acceptance: [Test matrix](docs/test-matrix/traceability.md) · User journeys: [UJ-001](docs/user-journeys/UJ-001-install-specs.md) · [UJ-002](docs/user-journeys/UJ-002-clarify-start.md) · [UJ-003](docs/user-journeys/UJ-003-happy-delivery.md) · [UJ-004](docs/user-journeys/UJ-004-rework-return.md) · [UJ-005](docs/user-journeys/UJ-005-git-authorization.md) · [UJ-006](docs/user-journeys/UJ-006-spec-approval.md) · [UJ-007](docs/user-journeys/UJ-007-fault-regression.md) · [UJ-008](docs/user-journeys/UJ-008-skip-terminate.md)
- Acceptance criteria: [AC-001](docs/acceptance-criteria/UJ-001-install-specs.md) · [AC-002](docs/acceptance-criteria/UJ-002-clarify-start.md) · [AC-003](docs/acceptance-criteria/UJ-003-happy-delivery.md) · [AC-004](docs/acceptance-criteria/UJ-004-rework-return.md) · [AC-005](docs/acceptance-criteria/UJ-005-git-authorization.md) · [AC-006](docs/acceptance-criteria/UJ-006-spec-approval.md) · [AC-007](docs/acceptance-criteria/UJ-007-fault-regression.md) · [AC-008](docs/acceptance-criteria/UJ-008-skip-terminate.md)
- [System architecture (Parts I–IV)](docs/system-architecture.md)
- [E2E plan & acceptance](docs/user-journey-e2e-plan.md) · [Journey video evidence](docs/user-journey-video-evidence.md) · [Live model probe](docs/live-model-probe.md) · [Promptfoo eval](docs/promptfoo-eval.md)
- [Evidence](docs/evidence.md) · [Retained evidence snapshots](results/retained/README.md) · [Gate report](docs/gate-report.md) · [Verification matrix](docs/verification.md) · [Demo runbook](docs/demo-runbook.md)
- Training docs: [01 Overview](docs/01-overview.md) · [02 Prerequisites](docs/02-prerequisites.md) · [03 Architecture](docs/03-architecture.md) · [04 Installation](docs/04-installation.md) · [05 User guide](docs/05-user-guide.md) · [06 Demo scenarios](docs/06-demo-scenarios.md) · [07 Hands-on labs](docs/07-hands-on-labs.md) · [08 Verification](docs/08-verification.md) · [09 Troubleshooting](docs/09-troubleshooting.md) · [10 FAQ](docs/10-faq.md) · [11 Quality checklist](docs/11-quality-checklist.md)
- Spec/plan docs: [POC plan](docs/poc-plan.md) · [Current state spec](docs/current-state-spec.md) · [Target state spec](docs/target-state-spec.md) · [Implementation prompt](docs/implementation-prompt.md) · [Framework notes](docs/framework-notes.md) · [Runtime probe](docs/runtime-probe.md) · [Lessons learned](docs/lessons-learned.md) · [Experience](docs/experience.md)
- Template pack used to build this POC: [rebuild-from-scratch.md](template/rebuild-from-scratch.md) · [template-adoption-guide.md](template/template-adoption-guide.md) · [poc-build-prompt.md](template/poc-build-prompt.md) · [starter/](template/starter/)
- Reusable assets: [reuse/adapt prompt](prompts/reuse-poc-template.md) (for new POCs from scratch, use the [from-scratch builder prompt](template/poc-build-prompt.md)) · [system architecture prompt](prompts/generate-system-architecture.md) · [plugin/skill bundle](plugins/jeff-codeflow-poc-template/README.md)
