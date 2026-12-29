# System Architecture — CodeFlow Workflow POC

- **Date:** 2026-12-28
- **Specification:** linked CodeFlow product/workflow article (URL and article title intentionally omitted from this repository).
- **Repository:** `codeflow-demo` (workspace root `/mnt/d/dev/codeflow-demo`)
- **Repository state:** local Git repository on `master` (latest full-live commit `d7af360`); remote `origin` = https://github.com/jeff-gitcode/codeflow-demo; `master` pushed and tracking `origin/master`; prior hosted CI run 52445057269 passed offline, deterministic-gate, and live-smoke; full-live push run 52496292016 passed offline and deterministic-gate, with live-smoke skipped (manual dispatch only); no PRs created.
- **Method:** source reading + targeted symbol search + local test/gate execution + specification (article) section reading, using `jeff-explore-code-skill` conventions.
- **Scope:** deterministic local POC of the article's human-gated five-role delivery workflow, specification approval rules, and evidence/quality concepts.

## Contents

- [Part I — System Architecture](#part-i--system-architecture)
- [Part II — System Detailed Design (deep dive)](#part-ii--system-detailed-design-deep-dive)
- [Part III — User Journeys](#part-iii--user-journeys)
- [Part IV — Verification Tooling Inventory](#part-iv--verification-tooling-inventory)

---

# Part I — System Architecture

## 1. Evidence availability

| Evidence source | Availability | Notes |
|---|---|---|
| Specification article | Available | Direct fetch returned a source-host verification page; mobile user-agent fetch returned full article HTML; extracted from `js_content` on 2026-12-28 |
| Repository source | Available | All files under `src/`, `evals/`, `tests/`, `scripts/`, `data/`, `docs/` inspected |
| Git history/blame/PRs | Local Git + remote origin available; PRs unavailable | Local `master` history exists and is pushed to GitHub origin; no PRs or pre-baseline history |
| CodeGraph/GitNexus | Not available in this workspace | Targeted `rg`/symbol search and direct reads used; no CodeGraph-derived call graph claimed |
| Runtime evidence | Available | Local tests, probe, gate, regression compare, CLI outputs recorded in `docs/evidence.md` |
| Model/runtime evidence | Optional local layer available | Local Ollama probe verified (llama3.2:3b live role reports for all five roles + qwen2.5:7b judge calibration); deterministic core makes no model calls; cloud providers NOT VERIFIED |

## 2. Architecture summary

The POC is a small layered Python application:

1. **Asset layer (`data/*.json`)** — five role definitions (`data/roles.json`), a read-only built-in workflow (`data/workflow_general_ai_team.json`), and an 11-document specification catalog (`data/spec_catalog.json`).
2. **Domain/engine layer (`src/codeflow_poc/`)** — clarification cards, workflow/role models and registry, specification library, stateful `WorkflowSession`, quality coverage/metrics, and regression compare.
3. **Adapter/scenario layer (`evals/`)** — deterministic scenario runner that drives the real engine, plus exact-output checks and run-record export.
4. **Entry/evidence layer (`scripts/`, `tests/`, CLI)** — offline tests, target probe, one-command gate, regression exports/compare, CLI demo, and documentation.

The POC is **not** a real CodeFlow product clone: role outputs are deterministic simulations (`engine` field = `deterministic-simulator` at `data/roles.json`), no model/network calls occur, and real file/Git operations are out of scope (`docs/build-contract.md`).

## 3. Component diagram

```mermaid
flowchart LR
    CLI["CLI: codeflow_poc.cli:main"] --> Demo["demo.drive_happy_flow"]
    Scen["evals.adapter.run_scenario"] --> Engine["engine.WorkflowSession"]
    Demo --> Engine
    Engine --> Clar["clarifications cards + requirement card"]
    Engine --> Specs["specs.SpecLibrary"]
    Engine --> WF["workflows.WorkflowDefinition / WorkflowRegistry"]
    Engine --> Roles["workflows.RoleDefinition"]
    Engine --> Qual["quality coverage / metrics / diff"]
    WF --> WorkflowData["data/workflow_general_ai_team.json"]
    Roles --> RoleData["data/roles.json"]
    Specs --> SpecData["data/spec_catalog.json"]
    Qual --> Engine
    Evals["evals.scenarios / runner / checks"] --> Scen
    Scripts["scripts probe / gate / regression"] --> Evals
    UI["Streamlit dashboard ui/app.py"] --> Scripts
    E2E["Playwright journeys tests/e2e"] --> UI
    E2E --> Allure["Allure results/report + screenshots"]
    UI --> Video["journey_evidence_video.py"]
    Video --> Media["MP4 + SRT/VTT + GIF + manifest"]
    Live["live_model.py / probe_live_model.py / run_live_workflow.py"] --> Ollama["Local Ollama runtime (optional live layer)"]
    Tests["tests/ unit/API tests"] --> Engine
```

## 4. Module inventory

| Module / file | Lines | Responsibility | Key symbols |
|---|---:|---|---|
| `src/codeflow_poc/config.py` | 42 | Environment-driven paths/mode/thresholds, live model settings, deterministic-mode validation | `Settings` (`:11`), `get_settings` (`:21`), `_validated_mode` (`:36`) |
| `src/codeflow_poc/workflows.py` | 194 | Role/workflow definitions, validation, read-only registry/copy | `RoleDefinition` (`:17`), `WorkflowNode` (`:44`), `WorkflowDefinition` (`:78`), `validate` (`:98`), `WorkflowRegistry` (`:147`), `copy_builtin` (`:168`), `load_roles` (`:186`), `load_builtin_workflow` (`:192`) |
| `src/codeflow_poc/clarifications.py` | 93 | Requirement card and five clarification cards | `RequirementCard` (`:9`), `ClarificationCard` (`:17`), `build_requirement_card` (`:65`), `build_clarification_cards` (`:81`) |
| `src/codeflow_poc/specs.py` | 220 | Spec documents, pending change inbox, human approval, scope matching, product protection | `SpecDocument` (`:15`), `SpecChangeSuggestion` (`:31`), `scope_matches` (`:47`), `SpecLibrary` (`:59`), `propose_change` (`:111`), `accept_change` (`:141`), `reject_change` (`:170`), `import_product_document` (`:183`) |
| `src/codeflow_poc/faults.py` | 18 | Opt-in demo faults and validation | `validate_fault` (`:8`), `fault_applies` (`:17`) |
| `src/codeflow_poc/engine.py` | 703 | Workflow session state machine, human gates, artifacts, snapshots, events, optional live role-report mode | `NodeStatus` (`:28`), `SessionState` (`:38`), `GateError` (`:47`), `ArtifactVersion` (`:52`), `Artifact` (`:60`), `PromptSnapshot` (`:74`), `NodeAttempt` (`:85`), `NodeState` (`:95`), `Event` (`:110`), `WorkflowSession` (`:117`), `_process_until_blocked_or_done` (`:221`), `_execute_node` (`:431`), `confirm_start` (`:551`), `approve_current` (`:586`), `reject_current` (`:607`), `return_upstream` (`:631`), `resolve_git_authorization` (`:657`), `terminate` (`:682`) |
| `src/codeflow_poc/quality.py` | 218 | Quality coverage, metrics, flow/decision helpers, artifact diff | `QualityItem` (`:18`), `quality_coverage` (`:138`), `format_quality_coverage` (`:147`), `completed_flow` (`:151`), `attempt_decisions` (`:161`), `metrics_summary` (`:170`), `artifact_diff` (`:199`) |
| `src/codeflow_poc/compare.py` | 61 | Run-record regression diff | `compare_records` (`:8`) |
| `src/codeflow_poc/demo.py` | 33 | Article-inspired happy-path driver | `drive_happy_flow` (`:14`), `run_example` (`:26`) |
| `src/codeflow_poc/cli.py` | 75 | `demo` / `specs` CLI subcommands | `_demo` (`:14`), `_specs` (`:38`), `main` (`:53`) |
| `src/codeflow_poc/evidence_tools.py` | 82 | Real subprocess/env helpers, regression path preparation, Git/retained-evidence helpers | `clean_env` (`:14`), `run_command` (`:23`), `ensure_regression_runs` (`:56`), `repo_git_info` (`:67`) |
| `src/codeflow_poc/allure_evidence.py` | 213 | Allure 3 result writer, trace attachment MIME, report generation/summarization | `AllureCase` (`:36`), `summarize_results` (`:164`), `allure_generate` (`:178`), `allure_generate_single_file` (`:194`) |
| `src/codeflow_poc/journey_video.py` | 1033 | Browser chapter recording, TTS narration/captions, ffmpeg mux/subtitles, media/GIF verification, manifest/index/allure video result | `StreamlitServer` (`:61`), `record_dashboard_chapter` (`:291`), `record_allure_chapter` (`:364`), `synthesize_chapter_narration` (`:505`), `combine_and_mux` (`:593`), `verify_video` (`:721`), `make_gif` (`:826`) |
| `src/codeflow_poc/live_model.py` | 315 | Optional local Ollama HTTP client, live role report, structured binary judge, labelled calibration | `LabelledJudgeCase` (`:17`), `OllamaClient` (`:107`), `judge_candidate` (`:201`), `calibrate_judge` (`:229`), `run_live_role_report` (`:264`) |
| `ui/app.py` | 292 | Real Streamlit Journey Verification Dashboard (real subprocess controls, runs/metrics, evidence/specs, regression compare) | `_run_action` (`:52`), `_render_actions` (`:77`) |
| `evals/scenarios.py` | 142 | Scenarios S1–S11 | `Scenario` (`:9`), `all_scenarios` (`:134`), `by_id` (`:138`) |
| `evals/adapter.py` | 294 | Scenario-to-engine adapter and exact summary outputs | `EvaluationCase` (`:39`), `run_scenario` (`:275`), `make_case_for` (`:283`) |
| `evals/checks.py` | 32 | Exact-output check | `CheckResult` (`:11`), `evaluate_case` (`:17`) |
| `evals/runner.py` | 54 | Suite runner + JSON export | `run_suite` (`:16`) |
| `evals/test_e2e.py` | 26 | Parametrized scenarios + negative control | `test_scenario_passes` (`:13`), `test_negative_control_missing_test_evidence_fails` (`:20`) |
| `evals/test_smoke.py` | 12 | Smoke check | `test_smoke_happy_path` (`:10`) |
| `scripts/probe_target.py` | 89 | Readiness probe (assets, start gate, happy flow) | `main` (`:19`) |
| `scripts/run_suite.py` | 43 | CLI scenario suite/export entry | `main` (`:19`) |
| `scripts/prepare_regression_demo.py` | 35 | Baseline/faulted/reverted export creation | `main` (`:17`) |
| `scripts/compare_runs.py` | 40 | Regression compare CLI with exit codes | `main` (`:18`) |
| `scripts/run_evals.sh` | 22 | One-command gate | Shell script (`:1-22`) |
| `scripts/generate_allure_report.py` | 40 | Generate Allure directory + single-file reports | `main` (`:20`) |
| `scripts/verify_allure_report.py` | 101 | Browser-verify reports and Playwright Trace Viewer | `_QuietHandler` (`:23`), `_open_results_and_first_test` (`:28`), `main` (`:37`) |
| `scripts/journey_evidence_video.py` | 244 | Record/narrate/mux/verify journey video + GIF + Allure result | `main` (`:99`) |
| `scripts/probe_live_model.py` | 198 | Optional Ollama availability, live role report, judge calibration, full multi-role live workflow probe | `_ollama_ps` (`:28`), `main` (`:38`) |
| `scripts/run_live_workflow.py` | 104 | Run full five-role workflow with live local Ollama reports and quality gate | `main` (`:29`) |
| `scripts/run_live_evals.sh` | 15 | Optional live probe + marker-live tests runner | Shell script (`:1-15`) |
| `tests/` | 796 | Unit/API tests (52 tests) | See `docs/traceability.md` |
| `tests/e2e/` | 351 | Streamlit+Playwright fixture + 4 real browser journeys (marker `e2e`) | `dashboard_url` (`conftest.py:37`), `browser` (`:74`), 4 journey test functions |
| `evals/test_live.py` | 78 | Optional live Ollama tests (availability/chat, judge calibration, role report, full five-role workflow; marker `live`) | 4 test functions |
| `evals/promptfoo/provider.py` | 43 | Promptfoo Python provider wrapping the real live role-report path | `call_api` (`:15`) |
| `scripts/run_promptfoo_eval.sh` | 45 | Optional Promptfoo validate + live role eval + stats gate runner | Shell script (`:1-45`) |
| `data/roles.json` | — | Five deterministic role definitions | `product_manager` (`:2`), `tech_expert` (`:15`), `review_expert` (`:28`), `e2e_expert` (`:41`), `delivery_expert` (`:54`) |
| `data/workflow_general_ai_team.json` | — | Built-in workflow nodes/edges | `start` (`:10`), `requirement_analysis` (`:16`), `development` (`:24`), `code_review` (`:32`), `integration_test` (`:41`), `git_commit_authorization` (`:50`), `delivery_closure` (`:61`), `end` (`:69`) |
| `data/spec_catalog.json` | 13 | 8 constraint + 3 architecture default docs | Entries `:2-12` (all empty/pending initially) |

## 5. Entry points and call flow

| Entry point | Type | Path |
|---|---|---|
| `python -m codeflow_poc demo` | CLI | `src/codeflow_poc/__main__.py` → `cli.main` (`src/codeflow_poc/cli.py:53`) → `_demo` (`:14`) → `WorkflowSession` + `drive_happy_flow` |
| `python -m codeflow_poc specs` | CLI | `_specs` (`src/codeflow_poc/cli.py:38`) → `SpecLibrary` |
| `WorkflowSession` | Python API | `src/codeflow_poc/engine.py:117` |
| `SpecLibrary` | Python API | `src/codeflow_poc/specs.py:59` |
| `WorkflowRegistry` | Python API | `src/codeflow_poc/workflows.py:147` |
| `evals.runner.run_suite` | Scenario runner | `evals/runner.py:16` → `evals.adapter.make_case_for` (`evals/adapter.py:283`) → `run_scenario` (`:275`) |
| `scripts/run_evals.sh` | Gate | Calls pytest, `probe_target.py`, `run_suite.py` (`scripts/run_evals.sh:1-22`) |
| `uv run streamlit run ui/app.py` | Real UI | Streamlit Journey Verification Dashboard with real subprocess controls |
| `JOURNEY_ALLURE_DIR=... uv run pytest -m e2e tests/e2e -q` | Browser E2E | 4 real Playwright journeys (`tests/e2e/journeys/`) |
| `uv run python scripts/generate_allure_report.py` / `verify_allure_report.py` | Report evidence | Allure directory + single-file reports; browser/trace verification |

### 5.1 Happy-path call chain

```text
cli._demo (cli.py:14)
  -> demo.drive_happy_flow (demo.py:14)
       -> WorkflowSession.accept_recommended_clarifications (engine.py:210)
            -> answer_clarification (engine.py:196)
       -> WorkflowSession.confirm_start("确认启动 Super Agent") (engine.py:551)
            -> _process_until_blocked_or_done (engine.py:221)
                 -> _execute_node(requirement_analysis) (engine.py:431)
                      -> _build_prompt_snapshot_text (engine.py:260)
                      -> _create_artifact_version (engine.py:398)
       -> WorkflowSession.approve_current (engine.py:586)
            -> _process_until_blocked_or_done -> development/review/integration_test
       -> WorkflowSession.approve_current -> git_commit_authorization waits
       -> WorkflowSession.resolve_git_authorization (engine.py:657)
            -> _process_until_blocked_or_done -> delivery_closure waits
       -> WorkflowSession.approve_current -> end -> SessionState.COMPLETED
```

```mermaid
sequenceDiagram
    participant Caller as CLI / caller
    participant S as WorkflowSession
    participant L as SpecLibrary
    participant Q as quality
    Caller->>S: accept_recommended_clarifications()
    Caller->>S: confirm_start(exact phrase)
    S->>S: execute requirement_analysis, wait for human
    Caller->>S: approve_current()
    S->>L: active_specs_for(target_path)
    S->>S: development -> code_review -> integration_test, wait
    Caller->>S: approve_current()
    S->>S: git_commit_authorization waits for choice
    Caller->>S: resolve_git_authorization(choice)
    S->>S: delivery_closure waits for human
    Caller->>S: approve_current()
    S->>S: end -> COMPLETED
    Caller->>Q: quality_coverage(session), metrics_summary(session)
```

### 5.2 Scenario/evidence chain

```text
scripts/run_evals.sh
  -> uv run pytest -q
       -> tests/test_*.py (engine/API)
       -> evals/test_e2e.py / test_smoke.py
            -> evals.adapter.make_case_for -> run_scenario -> real engine/API
            -> evals.checks.evaluate_case (exact output comparison)
  -> scripts/probe_target.py (workflow assets + start gate + happy flow)
  -> scripts/run_suite.py --export results/final/run_export.json
       -> evals.runner.run_suite (all S1–S11)
```

### 5.3 Level B UI / E2E / Allure flow

```mermaid
flowchart LR
    S["tests/e2e/conftest.py"] -->|starts headless Streamlit :8511| UI["ui/app.py dashboard"]
    T["tests/e2e/journeys/test_e2e_uj_*.py"] -->|Playwright real clicks| UI
    UI -->|real subprocesses| C["probe_target.py / demo / run_evals.sh / compare_runs.py"]
    C --> OUT["actual stdout/exit code rendered in dashboard"]
    T --> ALLURE["AllureCase JSON + PNG screenshots + Playwright trace"]
    ALLURE --> REPORT["Allure directory + single-file HTML"]
    REPORT --> VERIFY["verify_allure_report.py: browser + trace viewer check"]
```

- Fixture `tests/e2e/conftest.py` starts the dashboard with `DEMO_MODE=deterministic` and prepares regression exports (`ensure_regression_runs`).
- Each journey opens the real UI, clicks real buttons, waits for visible observed output, captures PNG screenshots/trace, and writes an `AllureCase` result (`src/codeflow_poc/allure_evidence.py:36`).
- `scripts/generate_allure_report.py` writes directory + single-file reports; `scripts/verify_allure_report.py` opens both in Chromium and clicks the trace attachment opener to verify the Playwright Trace Viewer.

### 5.4 Level B journey video/GIF pipeline

- `scripts/journey_evidence_video.py` starts the real Streamlit dashboard and a static HTTP Allure report server, records 1920×1080 dashboard/Allure/gallery chapters with Playwright, synthesizes edge-tts narration, builds captioned SRT/VTT, muxes H.264/AAC video with burned subtitles, verifies media/frames/audio, writes manifest/index/summary, creates a GIF, and adds an Allure video result.
- `src/codeflow_poc/journey_video.py` supplies `StreamlitServer`/`StaticServer`, chapter recorders (`record_dashboard_chapter`, `record_allure_chapter`, `record_gallery_chapter`), narration/caption helpers, ffmpeg muxing (`combine_and_mux`), media verification (`verify_video`), GIF conversion (`make_gif`), and Allure result/index writers.
- `--post-only` reuses raw chapter clips/metadata for narration/captions/mux/verification/GIF/report regeneration.

### 5.5 Optional live model/eval layer (Phase 7 + full multi-role extension)

- `OllamaClient` (`live_model.py:107`) uses stdlib HTTP against local Ollama `/api/tags` and `/api/chat`.
- `judge_candidate` (`:201`) asks the judge model for JSON `{verdict: pass|fail, reason}`; `calibrate_judge` (`:229`) runs 6 labelled good/bad cases and reports accuracy/results; `run_live_role_report` (`:264`) generates a live role report for the article-inspired requirement.
- `WorkflowSession(execution_mode="live", live_model=...)` (`engine.py:118-180`) executes all five role nodes through `run_live_role_report`. Each `PromptSnapshot` records `model` and `duration_s`, emits `live_model_report_generated`, and each artifact wraps the live model report with requirement, node, attempt, feedback, loaded specs, and role-specific fields. Human-confirmation gates, decision/outcome logic, fault injection, and the deterministic default remain unchanged.
- `scripts/probe_live_model.py` checks model availability, live role report, judge calibration, and the full five-role live workflow; writes `results/live-model-probe.json`; exits 0 only if all 4 checks pass.
- `scripts/run_live_workflow.py` runs the full five-role live workflow and writes `results/live-workflow.json`.
- `evals/test_live.py` adds 4 marker-`live` tests (excluded from default offline pytest); `scripts/run_live_evals.sh` runs probe + live tests.
- Optional Promptfoo eval: `evals/promptfoo/` + `scripts/run_promptfoo_eval.sh` wrap `run_live_role_report` in a Python provider with five role tests and echo-provider calibration; observed Promptfoo `0.128.0` `5 passed (100%)` / 25 assertions / 0 failed / 0 errors, calibration `1 passed` / `4 failed` (expected known-bad); hosted Promptfoo CI NOT VERIFIED.
- Observed (latest runner): probe `4/4`; role report `llama3.2:3b` 2.42s/814 chars; judge `qwen2.5:7b` 6/6 accuracy 1.000; live multi-role workflow `completed`, 5 role calls, 12.16s, five artifacts, quality `gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`; live tests `4 passed in 45.28s` via runner (direct `4 passed in 40.03s`).
- Observed full workflow script: `completed`; 5 live model calls; 19.29s total; artifact chars 1067/1133/746/905/1048; quality all passed; record `results/live-workflow.json`.

## 6. Run lifecycle and failure handling

Session states: `clarifying` → `ready` → `running` ↔ `waiting_confirmation` → `completed` or `terminated` (`src/codeflow_poc/engine.py:38`). Node states: `pending`, `running`, `waiting_confirmation`, `completed`, `failed`, `cancelled`, `skipped` (`engine.py:28`).

| Event / condition | Behavior | Source |
|---|---|---|
| Start called before all clarification cards resolved | `GateError`, session not started | `engine.py:551-577` |
| Start phrase not exactly `确认启动 Super Agent` | `GateError`, session not started | `engine.py:551-577` |
| Human role node reached | Producer artifact/snapshot created, node/session wait | `engine.py:431-548` |
| Condition node reached | Waits for allowed choice, no role artifact | `engine.py:443-451`, `engine.py:657-681` |
| Approve while not waiting on role node | `GateError` | `engine.py:578-606` |
| Reject current node with feedback | Attempt failed/rejected, feedback stored, node reruns, new version | `engine.py:607-630` |
| Return upstream from waiting role node | Allowed only if target equals node `reject_to`; target reruns with feedback | `engine.py:631-656` |
| Auto review rejection (`scripted_outcomes`) | Review attempt rejected, return to `development` with feedback | `engine.py:525-538` |
| Invalid Git authorization choice | `GateError` | `engine.py:657-681` |
| Terminate session | Current node failed, state `terminated`, `files_not_rolled_back=True`, artifacts preserved | `engine.py:682-703` |
| Missing test evidence fault (`missing_test_evidence`) | Integration artifact `evidence_complete=False`; quality reports missing evidence | `faults.py:8-18`, `engine.py:290-397`, `quality.py:80-136` |

## 7. Data flow and contracts

| Contract | Definition | Source |
|---|---|---|
| Clarification card | `id`, `question`, `options`, `recommended`, `answer`; resolved when non-empty answer | `clarifications.py:17-27` |
| Requirement card | `summary`, `recommended_plan`, `phasing`, `size_assessment` | `clarifications.py:9-14`, `:65-78` |
| Workflow node | `id`, `type`, `title`, optional `role`, `requires_human_confirmation`, `next_on_pass`, `reject_to`, `choices`, `next_by_choice` | `workflows.py:44-75` |
| Role definition | `id`, `name`, `short_name`, responsibilities, inputs/outputs, gate rules, engine, bound tools | `workflows.py:17-41`, `data/roles.json` |
| Artifact version | `version`, `attempt`, `content`, `evidence_complete` | `engine.py:52-57` |
| Prompt snapshot | `node_id`, `role_id`, `attempt`, `spec_ids`, `text`, `model`, `duration_s` | `engine.py:74-81` |
| Node attempt | `attempt`, `status`, `decision`, `feedback`, artifact version, prompt snapshot | `engine.py:85-91` |
| Event | `seq`, `type`, `node_id`, `detail` | `engine.py:110-114` |
| Spec document | `id`, `title`, `category`, `content`, `version`, `status`, `scope`, `history` | `specs.py:15-28` |
| Spec change suggestion | `id`, `doc_id`, proposed content/scope, source, `proposed_by`, status, reviewer/note | `specs.py:31-41` |
| Quality item | `category`, `status`, `detail` | `quality.py:18-21` |
| Run export | `run_id`, timestamp, mode, fault, scenarios (id/passed/score/outputs/reason), summary | `evals/runner.py:16-54` |
| Compare regression | `id`, `kind`, baseline/candidate passed/score | `codeflow_poc/compare.py:8-60` |

Built-in workflow (`data/workflow_general_ai_team.json`) mirrors the article's workflow table: requirement analysis (PM, human confirm) → development (Tech) → code review (Review, reject→development) → integration test (E2E, human confirm, reject→development) → Git authorization condition (`authorize_commit`/`verify_only`) → delivery closure (Delivery, human confirm) → end.

## 8. Dependencies and runtime topology

- **Runtime:** Python 3.14.4 (requires >=3.12), standard library only; pytest 9.2.0 dev dependency (`pyproject.toml`, `uv.lock`).
- **Filesystem:** read-only JSON asset loads from `data/` via `get_settings()` (`config.py:21`, mode validated by `_validated_mode` at `config.py:36`); test/gate exports write under `results/` when invoked with `RESULTS_DIR`.
- **Network/services:** deterministic default has no external services; optional live mode calls local Ollama HTTP (`127.0.0.1:11434`). No cloud providers, database, auth, or external API.
- **Topology:** single local process; CLI or pytest drives in-memory engine.

## 9. Tests, probes, and acceptance evidence

- Observed `65 passed, 8 deselected in 14.57s` for `uv run pytest -q`; gate rerun observed `65 passed, 8 deselected in 11.89s`.
- Probes: `scripts/probe_target.py` observed `target probe: 3/3 checks passed` (workflow assets, start gate, happy flow).
- Scenarios: `evals/test_e2e.py` covers S1–S11 (11 passing scenarios) plus negative control `missing_test_evidence` failing S1 as designed; `evals/test_smoke.py` adds 1.
- Unit/API tests: 52 across `tests/test_engine.py` (16), `test_specs.py` (7), `test_workflows.py` (5), `test_quality.py` (5), `test_compare.py` (5), `test_cli.py` (4), `test_clarifications.py` (2), `test_config.py` (3), `test_docs.py` (2), `test_manifests.py` (3).
- Regression: baseline 11/11, faulted 10/11 (`S1` pass→fail), reverted 11/11; compare exits 1/0.
- Real browser E2E: `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` observed `4 passed in 83.13s`; final Allure results `5/5 passed` (4 E2E + video); single-file + HTTP report browser-verified (`5 passed (100% of all tests)`); Playwright Trace Viewer opened.
- Final Allure report: `5/5 passed` (4 E2E + journey-video result); single-file + HTTP reports verified; trace viewer opens.
- Journey video/GIF: 83.072 s, 1920×1080 H.264, AAC mono 24 kHz, 12 captions, distinct sampled frames 3, max volume -2.0 dB, 4,030,223 bytes; GIF 1280×720, 4 fps, 83.0 s, 6,716,256 bytes; media checks all pass.
- Live model layer: `probe_live_model.py` observed `4/4` checks passed (llama3.2:3b role report 2.42 s/814 chars; qwen2.5:7b judge 6/6 accuracy 1.000; full live workflow 5 role calls/12.16 s); `evals/test_live.py` observed `4 passed in 45.28s` via runner (direct `40.03s`); `run_live_workflow.py` observed completed 5 live calls/19.29 s with quality all passed; optional Promptfoo eval observed 5 passed/25 assertions/0 failures/0 errors with calibration 1 pass/4 known-bad failures; local Ollama only.
- Full records: `docs/evidence.md`, `docs/gate-report.md`, `docs/verification.md`, `docs/user-journey-e2e-plan.md`, `docs/user-journey-video-evidence.md`.

## 10. Git history context

Local Git was initialized in Phase 0 (`6d2d963` baseline); subsequent commits cover Phases 1–4 (`e292135`, `3801e33`, `f8a4d6b`, `004e862`). The repository is published at https://github.com/jeff-gitcode/codeflow-demo (`origin/master` tracks pushed `master`); prior hosted CI run 52445057269 passed offline, deterministic-gate, and live-smoke; full-live commit `d7af360` push run 52496292016 passed offline and deterministic-gate, with live-smoke skipped. No PRs or pre-baseline history exist, so PR/blame claims remain unavailable; local/remote commit history is available for diff/revert review.

## 11. Technical debt, risks, and unknowns

| Risk / debt | Evidence | Status / mitigation |
|---|---|---|
| Article is a product walkthrough, not a formal spec; POC scope is inferred | `docs/input-requirements.md` scope decision | Documented as `INFERRED`; no silent requirement claims |
| Role outputs/artifacts are deterministic simulations, not real AI code/analysis | `data/roles.json` engine values; `docs/build-contract.md` | Explicitly labelled; real model integration is out of scope/NOT VERIFIED |
| No real file edits or Git commits | `docs/build-contract.md`; Git condition records choice only | Out of scope; `files_not_rolled_back` is a warning flag |
| Spec scope matching is simple path/glob matching, not semantic retrieval | `specs.py:47-56`; `tests/test_specs.py:63` | Documented; sufficient for deterministic POC, not production search |
| No persistence of sessions/specs across processes | `WorkflowSession` and `SpecLibrary` are in-memory (`engine.py:117`, `specs.py:59`) | Out of scope; add storage if needed |
| Live model layer optional; cloud providers / provider token accounting NOT VERIFIED | `docs/live-model-probe.md`, `docs/build-contract.md` | Local Ollama probe/judge and full five-role live workflow verified; deterministic gate remains model-free; no cloud keys |
| Browser/report tooling adds local dependencies and network-dependent trace viewer popup | `pyproject.toml` dev deps; E2E/Allure evidence | Verified locally and hosted CI run 52445057269 passed offline/deterministic-gate/live-smoke; full-live push run 52496292016 passed offline/deterministic-gate (live-smoke skipped); hosted browser E2E/video jobs not run |
| Git history/CodeGraph/GitNexus unavailable | This document §1 | Evidence limitation explicitly stated |

## 12. Required-evidence checklist

- [x] Located entry points (CLI, API, scenarios, scripts)
- [x] Built call chains with source `file:line` references
- [x] Examined dependencies (`pyproject.toml`, `uv.lock`, stdlib imports)
- [x] Checked relevant source and tests
- [x] Checked Git history — unavailable; stated explicitly
- [x] Checked blame/introducing changes — unavailable; stated explicitly
- [x] Checked related PRs — unavailable; stated explicitly
- [x] Distinguished observed evidence from inference/NOT VERIFIED
- [x] Documented affected components, risks, and assumptions

## 13. Limits of this architecture review

- Phases 5–7 local Streamlit/Playwright/Allure/video/GIF and local Ollama probe/judge/full five-role live behavior are verified locally; cloud model providers, desktop shell, mobile H5, and shared workspace behavior are NOT VERIFIED.
- Dynamic analysis is limited to executed local tests/probe/gate/regression/CLI/E2E/report-verification commands.
- No CodeGraph/GitNexus call graph was available; call chains come from direct source reading and symbol search.

---

# Part II — System Detailed Design (deep dive)

## 14. Detailed class and data model

```mermaid
classDiagram
    class WorkflowSession {
      +requirement: str
      +target_path: str
      +state: SessionState
      +node_states: dict
      +artifacts: dict
      +prompt_snapshots: list
      +events: list
      +confirm_start()
      +approve_current()
      +reject_current()
      +return_upstream()
      +resolve_git_authorization()
      +terminate()
    }
    class WorkflowDefinition {
      +id: str
      +read_only: bool
      +nodes: tuple
      +validate()
      +copy_as()
    }
    class WorkflowNode {
      +id: str
      +type: str
      +role: str
      +requires_human_confirmation: bool
    }
    class RoleDefinition {
      +id: str
      +name: str
      +engine: str
    }
    class Artifact {
      +node_id: str
      +versions: list
    }
    class ArtifactVersion {
      +version: int
      +attempt: int
      +content: str
      +evidence_complete: bool
    }
    class NodeState {
      +node_id: str
      +status: NodeStatus
      +attempts: list
    }
    class NodeAttempt {
      +attempt: int
      +status: NodeStatus
      +decision: str
      +feedback: str
    }
    class PromptSnapshot {
      +node_id: str
      +role_id: str
      +attempt: int
      +spec_ids: tuple
      +text: str
    }
    class Event {
      +seq: int
      +type: str
      +node_id: str
      +detail: str
    }
    class SpecLibrary {
      +propose_change()
      +accept_change()
      +reject_change()
      +active_specs_for()
      +import_product_document()
    }
    class SpecDocument {
      +id: str
      +category: str
      +content: str
      +version: int
      +status: str
      +scope: list
    }
    class SpecChangeSuggestion {
      +id: str
      +doc_id: str
      +status: str
    }
    WorkflowSession --> WorkflowDefinition
    WorkflowSession --> RoleDefinition
    WorkflowSession --> SpecLibrary
    WorkflowSession --> Artifact
    WorkflowSession --> NodeState
    WorkflowSession --> PromptSnapshot
    WorkflowSession --> Event
    WorkflowDefinition --> WorkflowNode
    Artifact --> ArtifactVersion
    NodeState --> NodeAttempt
    SpecLibrary --> SpecDocument
    SpecLibrary --> SpecChangeSuggestion
```

Internal invariants:

- `WorkflowSession.workflow.validate(roles)` runs in `__init__` (`engine.py:118-180`) before any transition.
- All records reside in memory; no persistence layer.
- `SpecDocument.is_active` requires `status == "active"` **and** non-empty content (`specs.py:26-28`).
- `WorkflowNode.next_by_choice` is stored as tuple pairs for frozen/hashable behavior; `branch_target` raises `KeyError` for unknown choice (`workflows.py:70-75`).

## 15. Key algorithms

### 15.1 Start gate and session initialization

`WorkflowSession.__init__` (`engine.py:118-180`) validates requirement text, loads roles/workflow/specs, validates workflow, generates clarification/requirement cards, initializes node states/artifacts/events, and emits `session_created`. `confirm_start` (`engine.py:551-577`) enforces:

1. session state is `clarifying`/`ready`;
2. every clarification card is resolved (`clarifications_resolved`, `engine.py:187-188`);
3. confirmation string matches `确认启动 Super Agent` exactly;
4. skip nodes are role nodes with `next_on_pass`;
5. only then sets `start_confirmed`, emits `start_confirmed`, and enters `_process_until_blocked_or_done`.

### 15.2 Workflow traversal and human gates

`_process_until_blocked_or_done` (`engine.py:221-259`) loops over nodes:

- `start` → follow `next_on_pass`;
- `end` → set `SessionState.COMPLETED`, clear current node, emit `session_completed`;
- skipped node → status `SKIPPED`, emit `node_skipped`, follow `next_on_pass`;
- otherwise execute `_execute_node`; `"wait"` sets `WAITING_CONFIRMATION` and stops the loop; `"auto_reject"` follows `reject_to`; `"completed"` follows `next_on_pass`.

`_execute_node` (`engine.py:431-548`):

- condition node → creates attempt, waits for a choice;
- role node → loads active specs for `self.target_path`, builds `PromptSnapshot`, creates artifact version, then:
  - human-confirmed role node → waits (`waiting_confirmation`);
  - auto node with `outcome == "reject"` → marks attempt/node failed, stores feedback for `reject_to`, returns `auto_reject`;
  - auto node pass → marks completed, returns `completed`.

### 15.3 Human decision methods

| Method | Preconditions | State effect | Source |
|---|---|---|---|
| `approve_current(feedback=None)` | waiting role node | attempt completed/approved; run next node(s) | `engine.py:586-606` |
| `reject_current(feedback)` | waiting role node; non-empty feedback | attempt failed/reject; rerun same node; preserve versions/attempts | `engine.py:607-630` |
| `return_upstream(target, feedback)` | waiting role node; `target == node.reject_to`; feedback | failed/return_upstream; rerun target with feedback | `engine.py:631-656` |
| `resolve_git_authorization(choice, feedback=None)` | waiting condition node; allowed choice | condition completed; record choice; run branch target | `engine.py:657-681` |
| `terminate(reason)` | not completed/terminated | active attempt failed/terminated; session terminated; warning flag set | `engine.py:682-703` |

### 15.4 Specification approval algorithm

`SpecLibrary` (`specs.py:59-220`) loads `data/spec_catalog.json` into `SpecDocument` objects with `status="pending_evidence"`, `version=0`, empty content, scope `["*"]`.

- `propose_change` (`specs.py:111-139`): rejects empty content; blocks AI (`proposed_by != "human"`) changes to `product` documents with `PermissionError`; creates `SpecChangeSuggestion` in `_changes`; active doc unchanged.
- `accept_change` (`specs.py:141-168`): requires non-empty human reviewer and pending status; increments document version, replaces content/scope, sets `status="active"`, appends history, marks suggestion `accepted`.
- `reject_change` (`specs.py:170-181`): requires human reviewer; marks suggestion `rejected`; active doc unchanged.
- `import_product_document` (`specs.py:183-214`): imports original text as active version 1; rejects duplicate ids.
- `active_specs_for` (`specs.py:90-97`): only active non-empty docs matching any scope via `scope_matches` (`specs.py:47-56`: wildcard, exact/dir prefix, `fnmatch` glob).

### 15.5 Quality, metrics, and artifact diff

`quality_coverage` (`quality.py:138-144`) returns four `QualityItem`s:

- Gate (`quality.py:37-50`): `passed` only when session completed and all required human-gate nodes are completed/skipped; `failed` when terminated; otherwise `not_evaluated`.
- Artifact (`quality.py:53-77`): checks completed role nodes have non-empty artifact versions; incomplete → `missing_evidence`; incomplete session → `not_evaluated`.
- Acceptance (`quality.py:80-100`): examines integration-test artifact latest version; missing/incomplete → `missing_evidence`; `Acceptance criteria: PASS/FAIL` markers decide `passed`/`failed`.
- Run evidence (`quality.py:103-135`): checks latest prompt snapshots and artifact `evidence_complete`; missing → `missing_evidence`; complete → `passed`.

`metrics_summary` (`quality.py:170-197`) computes deterministic counts and explicitly reports `token_usage = "not_measured (deterministic simulator; no model calls)"`. `artifact_diff` (`quality.py:199-218`) uses `difflib.unified_diff` over stored version contents.

### 15.6 Regression compare algorithm

`compare_records` (`compare.py:8-60`) indexes baseline/candidate scenarios by `id`. A regression is emitted when:

1. candidate scenario is missing (`missing_candidate_scenario`);
2. baseline `passed=True` and candidate `passed=False` (`pass_to_fail`);
3. `baseline_score - candidate_score > tolerance` (`score_drop`).

`scripts/compare_runs.py` (`scripts/compare_runs.py:18-40`) exits `1` if any regression, else `0`.

### 15.7 Clarification and requirement-card contract

- `build_requirement_card` (`clarifications.py:65-78`) creates a deterministic summary, recommended workflow plan, phasing note, and size assessment.
- `build_clarification_cards` (`clarifications.py:81-93`) returns five stable cards (scope, permission rule, denial behavior, output contract, acceptance criteria) with options and recommended answers; an unanswered card remains unresolved.
- Session answer handling lives in `answer_clarification` (`engine.py:196-209`) and `accept_recommended_clarifications` (`engine.py:210-213`); only non-empty answers count, and complete resolution moves the session to `READY`.

### 15.8 Scenario adapter, exact checks, and runner

- `Scenario` (`evals/scenarios.py:9-16`) fixes the scenario contract (`id`, `input`, `expected_output`, optional tools, `requirement_ids`, metadata); `all_scenarios`/`by_id` (`:134-142`) provide deterministic ordering/lookup.
- `run_scenario` (`evals/adapter.py:275-281`) dispatches scenario IDs to real engine/library calls (S1–S11), and `make_case_for` (`:283-294`) builds the evaluation case without hardcoding target outputs.
- `evaluate_case` (`evals/checks.py:17-32`) compares actual/expected output and tools, returning `score=1.0` or `0.0` plus a reason.
- `run_suite` (`evals/runner.py:16-54`) executes all scenarios, counts pass/fail, and writes comparable JSON exports containing scenario outputs, requirement IDs, and summary counts.

### 15.9 Configuration, CLI, probe, gate, and regression orchestration

- `get_settings` (`config.py:21`) reads `DEMO_MODE`, `RESULTS_DIR`, `POC_DATA_DIR`, `POC_LIVE_MODEL`, `POC_LIVE_JUDGE_MODEL`, and `OLLAMA_URL`; `_validated_mode` (`config.py:36`) rejects any `DEMO_MODE` other than `deterministic`. This is exercised by `tests/test_config.py::test_unsupported_demo_mode_rejected` and `tests/test_engine.py::test_unsupported_demo_mode_rejected`.
- The CLI (`cli.py:53-75`) exposes `demo` (`_demo`, `:14-35`) and `specs` (`_specs`, `:38-50`); `demo` drives the same `WorkflowSession` used by tests/scenarios.
- `scripts/probe_target.py:19-89` checks workflow/role assets, start-gate failures, and a happy flow; `scripts/run_suite.py:19-43` runs the scenario suite/export.
- `scripts/run_evals.sh:1-22` sets `RESULTS_DIR`/`DEMO_MODE`, runs pytest, target probe, and scenario suite, and prints the exact marker `== all demo gates passed ==`.
- Regression comparison is `codeflow_poc.compare.compare_records` (`compare.py:8-60`) plus `scripts/prepare_regression_demo.py:17-35` and `scripts/compare_runs.py:18-40`; exits 1 on pass-to-fail/missing/score drop beyond tolerance and 0 otherwise.

## 16. Error and exit-code catalog

| Source | Condition | Result |
|---|---|---|
| `WorkflowSession.__init__` (`engine.py:118`) | empty requirement | `ValueError` |
| `validate_fault` (`faults.py:8`) | unknown fault | `ValueError` |
| `confirm_start` (`engine.py:551`) | unresolved clarifications / wrong phrase / invalid skip | `GateError` |
| `approve_current` / `reject_current` / `return_upstream` (`engine.py:586`, `:522`, `:546`) | not waiting / invalid role / missing feedback / wrong target | `GateError` |
| `resolve_git_authorization` (`engine.py:657`) | not condition wait / invalid choice | `GateError` |
| `terminate` (`engine.py:682`) | already completed/terminated | `GateError` |
| `propose_change` (`specs.py:111`) | empty content / AI product rewrite | `ValueError` / `PermissionError` |
| `accept_change`/`reject_change` (`specs.py:141`, `:170`) | missing reviewer / non-pending change | `ValueError` |
| `scripts/run_suite.py` | scenario suite failures | exit `1`, else `0` |
| `scripts/compare_runs.py` | regression found | exit `1`, else `0` |
| `codeflow_poc demo` | CLI success | exit `0`; no-command usage exit `2` (`tests/test_cli.py:32`) |

## 17. Design rationale traceability

| Requirement | Design decision | Code | Tests/scenarios |
|---|---|---|---|
| FR-01/FR-02 | Clarification cards + exact start phrase | `clarifications.py:65-93`, `engine.py:551-577` | S1/S2, `tests/test_engine.py:42-90` |
| FR-03 | Data-driven built-in roles/workflow, validated on session creation | `data/roles.json`, `data/workflow_general_ai_team.json`, `workflows.py:98-129` | S1/S2, `tests/test_workflows.py:16-47` |
| FR-04/FR-05 | One attempt per node execution; prompt snapshot/artifact version/event per attempt; waiting state for human gates | `engine.py:221-548` | S1–S4, `tests/test_engine.py:92-183` |
| FR-06 | Reject/rerun and return-upstream preserve attempts; feedback propagates | `engine.py:586-656` | S3/S4/S8, `tests/test_engine.py:113-183` |
| FR-07 | Condition node with two allowed Git choices; no real Git operation | `engine.py:657-681`, `data/workflow_general_ai_team.json:50-59` | S1/S5, `tests/test_engine.py:169-183` |
| FR-08 | Skip list validated at start; terminate marks current failed and sets warning | `engine.py:551-577`, `engine.py:682-703` | S9/S10, `tests/test_engine.py:83-90`, `:185-212` |
| FR-09/FR-10 | Catalog with empty pending docs; approval inbox; scope filter; product protection | `specs.py:59-220` | S6/S7, `tests/test_specs.py:10-106` |
| FR-11 | Four-category quality coverage with explicit missing/un-evaluated statuses; metrics without fake token counts | `quality.py:138-197` | S1/S5/S10, `tests/test_quality.py:31-63`, `tests/test_engine.py:214-222` |
| FR-12 | Unified diff across stored artifact versions | `quality.py:199-218` | S8, `tests/test_quality.py:79-91` |
| FR-13 | Read-only builtin workflow; editable copy; registry blocks overwrite | `workflows.py:93-96`, `:147-174` | S11, `tests/test_workflows.py:49-59` |

## 18. Change recipes

- **Add clarification card:** edit `_TEMPLATES` in `clarifications.py:44-62`; update S2's count expectation in `evals/scenarios.py` and tests; run `uv run pytest -q`.
- **Add target scenario:** add `Scenario` in `evals/scenarios.py`, add runner branch in `evals/adapter.py` mapping and `_SCENARIO_RUNNERS`, run gate.
- **Add fault:** add name in `faults.py:5`, apply in `faults.py:17`/engine quality path, add negative control in `evals/test_e2e.py` and/or `tests/test_engine.py`, verify regression compare.
- **Add spec document:** append entry to `data/spec_catalog.json`, add unit test for catalog counts/scope matching.
- **Change workflow:** edit `data/workflow_general_ai_team.json` (keep built-in read-only), run `uv run pytest -q` to revalidate nodes/roles/targets.
- **Upgrade runtime:** update `.python-version`/`requires-python`/`pyproject.toml`, run `uv lock`/`uv sync`, rerun gate and update evidence.

## 19. Detailed verification coverage matrix

| Component/behavior | Unit tests | Scenario/e2e | Probe | Evidence |
|---|---|---|---|---|
| Clarification cards/requirement card | `tests/test_clarifications.py` | S1/S2 | `scripts/probe_target.py` indirectly | `docs/evidence.md` |
| Start gate | `tests/test_engine.py:42-90` | S2 | probe start_gate | `docs/evidence.md` |
| Happy workflow/evidence | `tests/test_engine.py:92-111`, `tests/test_quality.py:41-63` | S1 | probe happy_flow | `docs/evidence.md` |
| Reject/return/rework | `tests/test_engine.py:113-183` | S3/S4/S8 | — | `docs/evidence.md` |
| Git authorization | `tests/test_engine.py:169-183` | S1/S5 | — | `docs/evidence.md` |
| Skip/terminate | `tests/test_engine.py:83-90`, `:185-212` | S9/S10 | — | `docs/evidence.md` |
| Spec library | `tests/test_specs.py` | S6/S7 | — | `docs/evidence.md` |
| Workflow assets/registry | `tests/test_workflows.py` | S11 | probe workflow_assets | `docs/evidence.md` |
| Regression compare | `tests/test_compare.py` | fault/revert runs | — | `docs/evidence.md` |
| CLI | `tests/test_cli.py` | — | — | `docs/evidence.md` |

---

# Part III — User Journeys

Dedicated artifacts:
- User journeys: [UJ-001](user-journeys/UJ-001-install-specs.md) · [UJ-002](user-journeys/UJ-002-clarify-start.md) · [UJ-003](user-journeys/UJ-003-happy-delivery.md) · [UJ-004](user-journeys/UJ-004-rework-return.md) · [UJ-005](user-journeys/UJ-005-git-authorization.md) · [UJ-006](user-journeys/UJ-006-spec-approval.md) · [UJ-007](user-journeys/UJ-007-fault-regression.md) · [UJ-008](user-journeys/UJ-008-skip-terminate.md)
- Acceptance criteria: [AC-001](acceptance-criteria/UJ-001-install-specs.md) · [AC-002](acceptance-criteria/UJ-002-clarify-start.md) · [AC-003](acceptance-criteria/UJ-003-happy-delivery.md) · [AC-004](acceptance-criteria/UJ-004-rework-return.md) · [AC-005](acceptance-criteria/UJ-005-git-authorization.md) · [AC-006](acceptance-criteria/UJ-006-spec-approval.md) · [AC-007](acceptance-criteria/UJ-007-fault-regression.md) · [AC-008](acceptance-criteria/UJ-008-skip-terminate.md)
- Consolidated mapping: [test-matrix/traceability.md](test-matrix/traceability.md)
- Level B browser journey plan/acceptance: [user-journey-e2e-plan.md](user-journey-e2e-plan.md)
- Level B journey video evidence: [user-journey-video-evidence.md](user-journey-video-evidence.md)
- Level B live model probe/calibration: [live-model-probe.md](live-model-probe.md)

## 20. Actors and surfaces

| Actor | Goal | Surface |
|---|---|---|
| Developer/operator | Install and verify POC | CLI + `scripts/` |
| Developer/requester | Drive requirement → delivery with human gates | Python API / CLI demo |
| Reviewer/human approver | Approve/reject/return/authorize/spec decisions | Session API methods |
| Evaluator/CI reviewer | Check gate/regression/evidence | pytest/scripts/docs |

Level A journeys are CLI/API/test-driven. Level B Phase 5 adds the real Streamlit dashboard `ui/app.py` and four real browser journeys (E2E-UJ-001–E2E-UJ-004), exercised by Playwright and documented in [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md); see `docs/evidence.md` for observed results.

## 21. Journey map

```mermaid
flowchart LR
    J1["First-time setup + specs"] --> J2["Requirement clarification + start"]
    J2 --> J3["Five-role delivery happy path"]
    J3 --> J4["Review/integration rework"]
    J3 --> J5["Git authorization choice"]
    J2 --> J6["Spec proposal + human approval"]
    J3 --> J7["Fault + regression compare"]
    J2 --> J8["Termination"]
```

| ID | Journey | Actor | Entry point | Acceptance signal | Evidence |
|---|---|---|---|---|---|
| UJ-001 | Install and inspect catalog | developer | `uv sync`, `python -m codeflow_poc specs` | 8/3/0 catalog counts, 11 pending empty | `docs/evidence.md` |
| UJ-002 | Clarify and start | requester | `WorkflowSession` / scenario S2 | unresolved/wrong phrase blocked; exact phrase starts | `tests/test_engine.py:42-90`, S2 |
| UJ-003 | Happy delivery | requester/reviewer | `python -m codeflow_poc demo` | completed; 5 artifacts; all quality passed | `docs/evidence.md` |
| UJ-004 | Rework/return | reviewer/dev | S3/S4/S8 API calls | attempts/versions preserved; completed | `tests/test_engine.py:113-183` |
| UJ-005 | Git authorization | approver | S1/S5 | choice recorded; delivery artifact contains choice | `tests/test_engine.py:169-183` |
| UJ-006 | Spec proposal/approval | requester/human reviewer | `SpecLibrary` / S6/S7 | pending doesn't change active; human accept versions; product AI rewrite blocked | `tests/test_specs.py` |
| UJ-007 | Fault/regression | evaluator | `prepare_regression_demo.py`, `compare_runs.py` | faulted exit 1, reverted exit 0 | `docs/evidence.md` |
| UJ-008 | Terminate | requester | S9 / `terminate()` | current failed; artifacts preserved; warning flag | `tests/test_engine.py:185-199` |

### Level B browser journeys (E2E)

| E2E journey | Dashboard surface / real subprocesses | Playwright test | Observed |
|---|---|---|---|
| E2E-UJ-001 readiness | Run target probe; Run specs CLI | `tests/e2e/journeys/test_e2e_uj_001_readiness_real.py` | passed; 3 PNGs + trace |
| E2E-UJ-002 workflow demos | Run happy-path demo; Run fault demo | `tests/e2e/journeys/test_e2e_uj_002_workflow_demo_real.py` | passed; 2 PNGs + trace |
| E2E-UJ-003 gate/metrics | Run full deterministic gate; Runs & metrics; Evidence & specs | `tests/e2e/journeys/test_e2e_uj_003_gate_metrics_real.py` | passed; 3 PNGs + trace |
| E2E-UJ-004 regression compare | Compare baseline vs faulted/reverted | `tests/e2e/journeys/test_e2e_uj_004_regression_compare_real.py` | passed; 2 PNGs + trace |

## 22. Journey walkthroughs

### UJ-001 — Install and inspect catalog

- **Preconditions:** repository root, uv installed.
- **Steps:** run `uv sync`; run `uv run python -m codeflow_poc specs`.
- **Expected:** catalog counts `{constraints:8, architecture:3, product:0}`, `active=[]`, 11 pending empty specs.
- **Observed evidence:** `docs/evidence.md` (specs CLI output, sync exit 0).
- **Failure/recovery:** uv missing → install uv; dependency failure → check `uv.lock`/network; empty defaults are intentional (empty docs not loaded).

### UJ-002 — Clarify and start

- **Preconditions:** new `WorkflowSession`.
- **Steps:** attempt `confirm_start` before resolving cards → blocked; resolve cards (recommended or custom); attempt wrong phrase → blocked; call `confirm_start("确认启动 Super Agent")` → requirement analysis waits.
- **Expected:** unresolved and wrong-phrase blocked; first node `requirement_analysis:waiting_confirmation`.
- **Observed evidence:** scenario S2, `tests/test_engine.py:42-90`, probe `start_gate`.
- **Failure/recovery:** see troubleshooting table `docs/09-troubleshooting.md`.

### UJ-003 — Happy delivery

- **Preconditions:** clarification cards resolved.
- **Steps:** `python -m codeflow_poc demo` (or API `confirm_start` → approve requirement analysis → approve integration test → `resolve_git_authorization("authorize_commit")` → approve delivery closure).
- **Expected:** `status=completed`; flow six nodes; artifacts 5; prompt snapshots 5; quality all passed; authorization `authorize_commit`.
- **Observed evidence:** `docs/evidence.md`, scenario S1, probe `happy_flow`.
- **Pain point/opportunity:** manual API sequence requires caller discipline; a higher-level driver (`drive_happy_flow`) exists for demo/tests only (`demo.py:14`).

### UJ-004 — Review rejection / integration return

- **Preconditions:** session started; review scripted to reject or integration test waiting.
- **Steps:** review reject path returns to development automatically; integration-test path calls `return_upstream("development", feedback)`; finish remaining gates.
- **Expected:** attempts increment; artifact versions increment; decisions preserved (`reject,pass` or `return_upstream,approve`); diff shows feedback/attempt 2.
- **Observed evidence:** scenarios S3/S4/S8, `tests/test_engine.py:113-183`, `tests/test_quality.py:79-91`.

### UJ-005 — Git authorization

- **Preconditions:** integration test approved; condition node waiting.
- **Steps:** invalid choice → `GateError`; choose `authorize_commit` or `verify_only`; continue delivery.
- **Expected:** choice recorded in evidence and delivery artifact; `verify_only` appears in artifact content.
- **Observed evidence:** scenarios S1/S5, `tests/test_engine.py:169-183`.

### UJ-006 — Specification proposal and approval

- **Preconditions:** `SpecLibrary` default catalog.
- **Steps:** `propose_change` → document remains pending/inactive; `accept_change(change_id, reviewer="human")` → version 1 active; scope match loads only for target paths; `reject_change` leaves active unchanged; product doc AI rewrite raises `PermissionError`.
- **Expected:** pending/active separation, version history, scope filter, product preservation.
- **Observed evidence:** scenarios S6/S7, `tests/test_specs.py:10-106`.

### UJ-007 — Fault and regression compare

- **Preconditions:** baseline suite run.
- **Steps:** `uv run python scripts/prepare_regression_demo.py`; compare baseline vs faulted; compare baseline vs reverted.
- **Expected:** baseline 11/11; faulted 10/11 (`S1` pass→fail); reverted 11/11; compare exits 1/0.
- **Observed evidence:** `docs/evidence.md`, `docs/gate-report.md`.

### UJ-008 — Termination

- **Preconditions:** session waiting at requirement analysis.
- **Steps:** call `terminate("reason")`.
- **Expected:** `status=terminated`; current node failed; decision `terminated`; `files_not_rolled_back=True`; artifacts preserved.
- **Observed evidence:** scenario S9, `tests/test_engine.py:185-199`.

## 23. Journey coverage matrix

| Journey | Docs | Tests/probes | Scripts/entry | Verified evidence |
|---|---|---|---|---|
| UJ-001 | `04-installation.md`, `05-user-guide.md` | `tests/test_cli.py`, `tests/test_specs.py` | CLI `specs` | `docs/evidence.md` |
| UJ-002 | `01-overview.md`, `05-user-guide.md` | `tests/test_engine.py:42-90`, S2 | API/CLI demo | `docs/evidence.md` |
| UJ-003 | `06-demo-scenarios.md` | S1, smoke, probe | `cli demo`, gate | `docs/evidence.md` |
| UJ-004 | `06-demo-scenarios.md`, `07-hands-on-labs.md` | S3/S4/S8, engine tests | `run_suite` | `docs/evidence.md` |
| UJ-005 | `05-user-guide.md`, `06-demo-scenarios.md` | S1/S5, engine tests | CLI `--authorization` | `docs/evidence.md` |
| UJ-006 | `04-installation.md`, `07-hands-on-labs.md` | `tests/test_specs.py`, S6/S7 | API/CLI specs | `docs/evidence.md` |
| UJ-007 | `08-verification.md`, `demo-runbook.md` | `tests/test_compare.py` | regression scripts | `docs/gate-report.md` |
| UJ-008 | `06-demo-scenarios.md` | S9, engine tests | API/CLI | `docs/evidence.md` |

Full dedicated journey/acceptance/test/evidence mapping: [`docs/test-matrix/traceability.md`](test-matrix/traceability.md).

## 24. Pain points and opportunities

- No persistent store: every session/spec lives in memory; the local Streamlit dashboard exists for verification but has no persistence-backed editor; opportunities: JSON store, persisted runs/specs, artifact editor.
- Human decision sequence is explicit API calls; opportunity: guided CLI wizard/UI with confirmation prompts.
- Article sections on Skills/MCP, MCP registry, scheduled tasks, completion hooks, mobile H5, and shared workspaces are unmodeled; opportunities: separate POCs with their own evidence gates.
- No real model integration: opportunity: optional provider adapter behind a new `engine` implementation while preserving deterministic tests.

## 25. Journey evidence checklist

- [x] Entry points identified and exercised locally
- [x] Exact commands and observed outputs recorded in `docs/evidence.md`
- [x] Scenario/test mapping recorded in `docs/traceability.md`
- [x] Failure/recovery documented in `docs/09-troubleshooting.md`
- [x] Unexecuted/out-of-scope items marked NOT VERIFIED
- [x] No secrets, credentials, private URLs, or real PII used

## 26. Journey verification cheat-sheet

| Command | Observed result | Evidence |
|---|---|---|
| `uv run pytest -q` | `65 passed, 8 deselected in 14.57s`; exit 0 | `docs/evidence.md` |
| `uv run python scripts/probe_target.py` | `target probe: 3/3 checks passed`; exit 0 | `docs/evidence.md` |
| `RESULTS_DIR=results/final bash scripts/run_evals.sh` | exit 0; final marker `== all demo gates passed ==` | `docs/evidence.md` |
| `uv run python scripts/prepare_regression_demo.py` | baseline 11/11; faulted 10/11; reverted 11/11 | `docs/evidence.md` |
| compare faulted | exit 1; S1 pass_to_fail | `docs/evidence.md` |
| compare reverted | exit 0; no regression | `docs/evidence.md` |
| `uv run python -m codeflow_poc demo` | completed; quality all passed | `docs/evidence.md` |
| `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` | `4 passed in 83.13s`; exit 0 | `docs/evidence.md`, `docs/user-journey-e2e-plan.md` |
| `uv run python scripts/generate_allure_report.py` | 4/4 results; directory + single-file report generated | `docs/evidence.md` |
| `uv run python scripts/verify_allure_report.py` | single/HTTP reports verified (5/5); Playwright Trace Viewer opened | `docs/evidence.md`, `assets/screenshots/` |
| `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` | 83.072s 1080p H.264/AAC video, 12 captions; GIF 1280×720 4 fps 83.0s; all checks pass | `docs/evidence.md`, `docs/user-journey-video-evidence.md`, `assets/journey-evidence-video.gif` |
| `uv run python scripts/probe_live_model.py` | `live model probe: 4/4 checks passed`; role report 2.42s/814 chars; judge qwen2.5:7b 6/6 accuracy 1.000; full live workflow 5 role calls/12.16s | `docs/evidence.md`, `docs/live-model-probe.md` |
| `uv run pytest -m live evals/test_live.py -q` | `4 passed in 40.03s` direct; runner `4 passed in 45.28s`; exit 0 | `docs/evidence.md`, `docs/live-model-probe.md` |
| `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | `completed`; 5 live calls, 19.29s; artifacts 5; quality all passed; exit 0 | `docs/evidence.md`, `docs/live-model-probe.md` |
| `PROMPTFOO_BIN=/path/to/promptfoo bash scripts/run_promptfoo_eval.sh` | Promptfoo `0.128.0`; 5 passed/25 assertions/0 failures/0 errors; calibration 1 passed/4 failed (expected known-bad); exit 0 | `docs/evidence.md`, `docs/promptfoo-eval.md` |

---

# Part IV — Verification Tooling Inventory

## 27. Verification stack at a glance

| Layer | Exists? | Verified? | Notes |
|---|---|---|---|
| L0 Offline unit/API tests | Yes | Yes (`65 passed`) | pytest 9.2.0; no network/model |
| L1 Target readiness probe | Yes | Yes (`3/3`) | `scripts/probe_target.py` |
| L2 Deterministic scenario/e2e layer | Yes | Yes (`11/11` scenarios + negative control) | `evals/` |
| L2b Optional live model/eval layer | Yes (Phase 7 + full multi-role) | Yes (`4/4` probe, `4` live tests, full 5-role live workflow, Promptfoo 5/5) | `live_model.py`, `probe_live_model.py`, `run_live_workflow.py`, `evals/test_live.py`, `evals/promptfoo/`, `run_promptfoo_eval.sh`; local Ollama + Promptfoo |
| L3 One-command gate | Yes | Yes (exit 0, exact marker) | `scripts/run_evals.sh` |
| L4 Regression compare | Yes | Yes (faulted exit 1 / reverted 0) | `scripts/prepare_regression_demo.py`, `compare_runs.py` |
| L5 Evidence/trace inspection | Yes | Yes for deterministic artifacts/quality/events + Playwright traces | In-memory objects + JSON export + Playwright trace files/Allure |
| L6 UI/dashboard/report | Yes (Phase 5) | Yes | `ui/app.py` Streamlit + Allure 3 reports + browser verification |
| L6b Real browser E2E | Yes (Phase 5) | Yes (`4 passed in 83.13s`) | Playwright journeys (`tests/e2e/`) + screenshot/trace attachments |
| L6c Journey video/GIF | Yes (Phase 6) | Yes | 83.072s MP4 + SRT/VTT + GIF + manifest/Allure video result; media verification passed |
| L7 Hosted CI | Yes (`workflow_dispatch`) | Yes (prior 3/3; full-live push offline/gate) | `.github/workflows/ci.yml`; prior run 52445057269: offline + deterministic-gate + live-smoke; full-live run 52496292016: offline + deterministic-gate, live-smoke skipped |

## 28. Repo-native verification components

| Component | Type | Exact entry command | What it verifies | Verified evidence |
|---|---|---|---|---|
| Unit/API tests | pytest suite | `uv run pytest -q` | engine gates, spec library, workflows, quality, compare, CLI, config, docs, manifests | 65 passed |
| Scenario e2e suite | pytest + adapter | included in pytest | S1–S11 deterministic outcome + negative control | 11/11 + 1 negative control pass |
| Smoke | pytest | included in pytest | S1 happy path | 1 pass |
| Target probe | Python script | `uv run python scripts/probe_target.py` | workflow assets, start gate, happy flow | 3/3 checks |
| Suite exporter | Python script | `uv run python scripts/run_suite.py --export <path>` | scenario pass/fail export | 11/11 |
| Regression prep/compare | Python scripts | `uv run python scripts/prepare_regression_demo.py`; `uv run python scripts/compare_runs.py ...` | baseline/faulted/reverted diff | faulted exit 1, reverted exit 0 |
| Gate | Bash script | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | offline tests + probe + scenarios | exit 0, exact marker |
| CLI demo/specs | CLI | `uv run python -m codeflow_poc demo` / `specs` | user-facing deterministic flows | observed outputs recorded |
| Streamlit dashboard | Streamlit app | `uv run streamlit run ui/app.py` | real controls/subprocesses and views | exposed via E2E journeys; screenshots in `assets/screenshots/` |
| Real browser E2E | pytest + Playwright | `JOURNEY_ALLURE_DIR=results/journey-video/allure-results uv run pytest -m e2e tests/e2e -q` | 4 real dashboard journeys | `4 passed in 83.13s`; 4 Allure results; 10 PNGs; 4 traces |
| Allure report generation/verification | Python scripts | `uv run python scripts/generate_allure_report.py`; `uv run python scripts/verify_allure_report.py` | single-file + HTTP report and trace viewer | final 5/5 passed; reports verified; trace viewer opened |
| Journey video/GIF pipeline | Python script + library | `uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7` | dashboard/Allure/gallery chapters, narration/captions, mux, media verify, GIF, Allure video result | 83.072s MP4, 12 captions, GIF 83.0s; all checks pass |
| Live model probe | Python script | `uv run python scripts/probe_live_model.py` | model availability, live role report, judge calibration, full multi-role workflow | `4/4 checks passed`; record `results/live-model-probe.json` |
| Live model tests | pytest + runner | `uv run pytest -m live evals/test_live.py -q`; `bash scripts/run_live_evals.sh` | live chat, judge calibration, role report, full five-role workflow | `4 passed in 40.03s` direct; runner `4 passed in 45.28s` |
| Live full workflow | Python script | `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | all five role nodes with live reports | `completed`; 5 live calls, 19.29s; quality all passed |

## 29. Installed tooling/package availability

Observed locally:

| Tool | Check | Observed | Status |
|---|---|---|---|
| Python | `python3 --version` | `3.14.4` | Available |
| uv | `uv --version` | `0.11.7` | Available |
| pytest | uv sync / isolated venv | `9.2.0` | Installed via dev group |
| pytest CLI on system path | `/home/jeffl/.local/bin/pytest --version` | failed with `ModuleNotFoundError: pytest` in system Python | Use `uv run pytest`, not system `pytest` |
| Model runtime (optional live layer) | local Ollama HTTP API + probe | Ollama 0.21.0; llama3.2:3b and qwen2.5:7b present; qwen2.5:7b 5.4 GB, 31%/69% CPU/GPU observed | Used in probe/live tests/full 5-role live workflow; cloud providers NOT VERIFIED |
| Playwright / Streamlit / edge-tts / Pillow | uv dev deps | playwright 1.66.1, streamlit 1.69.0, edge-tts 7.4.3, pillow 13.0.0 installed | Available / used in Phases 5–6 |
| Chromium for E2E | cached Playwright browsers | `chromium-1232/1255/1260` present; E2E passed | Verified via 4 journeys |
| Allure 3 CLI | `/tmp/allurecheck/node_modules/.bin/allure` | reports generated/verified with Allure 3.34.1 | Verified locally |
| ffmpeg / ffprobe | PATH | `/usr/bin/ffmpeg`, `/usr/bin/ffprobe` used for mux/subtitles/GIF/ffprobe verification | Verified in Phase 6 |
| Ollama + local models | `ollama list` | 0.21.0; 8 models incl. llama3.2:3b, qwen2.5:7b | Used/verified in local probe, judge, and full 5-role live workflow |

## 30. UI/dashboard/reporting components (implemented vs pending)

- **Implemented/verified (Phase 5):** Streamlit dashboard (`ui/app.py`), Playwright real browser E2E (`tests/e2e/`), Allure 3 directory + single-file reports, PNG screenshots and Playwright traces attached with the dedicated MIME type; report/trace viewer verified in Chromium.
- **Implemented/verified (Phase 6):** narrated/subtitled 83.072s 1920×1080 H.264/AAC journey video (12 captions), GIF 1280×720 4 fps 83.0s, manifest/index/summary, Allure video result (final report 5/5).
- **Implemented/verified (Phase 7 + full multi-role extension):** Ollama `llama3.2:3b` live role reports for all five roles via `execution_mode="live"` + `qwen2.5:7b` calibrated binary judge (6/6); `probe_live_model.py` `4/4`, live tests `4 passed`, full workflow `5/5` role calls with quality all passed; optional Promptfoo live role eval `5 passed`/25 assertions/0 failures/0 errors with calibration `1 passed`/`4 failed` (expected known-bad).
- **Out of scope / NOT VERIFIED:** cloud model providers, provider token accounting, trajectory/component/conversational metrics over a real live agent trace.
- **Not implemented/out of scope:** external observability/tracing (Langfuse/Phoenix/Jaeger/OpenTelemetry), shared workspace/mobile H5/notifications/CI reporting.

## 31. Journey-to-tooling matrix

| Journey | Primary components | Terminal/API surface | Evidence artifact | Optional enhancement |
|---|---|---|---|---|
| UJ-001 setup/specs | `SpecLibrary`, CLI specs, pytest | `python -m codeflow_poc specs` | `docs/evidence.md` | JSON catalog dump/UI |
| UJ-002 clarify/start | `WorkflowSession` gates, S2 | API / tests | `docs/evidence.md`, S2 | Guided CLI/UI wizard |
| UJ-003 happy delivery | engine + demo + probe + gate | `python -m codeflow_poc demo`, gate | `run_export.json`, `docs/evidence.md` | Dashboard timeline |
| UJ-004 rework/return | engine attempts/artifacts, S3/S4/S8 | API/tests | artifact versions/diff | Diff viewer UI |
| UJ-005 Git authorization | condition node, S1/S5 | API/CLI flag | delivery artifact + events | Approval UI |
| UJ-006 spec approval | `SpecLibrary`, S6/S7 | API/CLI specs | docs/evidence | Change inbox UI |
| UJ-007 regression | compare scripts, S1 fault | scripts | `results/regression-demo/*.json` | CI job/report |
| UJ-008 terminate | engine terminate, S9 | API/tests | events/quality | Stop confirmation UI |

### Level B browser-journey tooling

| E2E journey | Primary components | Surface | Evidence artifact |
|---|---|---|---|
| E2E-UJ-001 readiness | `ui/app.py`, `scripts/probe_target.py`, specs CLI | Journey runner + Evidence & specs | 3 PNGs + trace + Allure result |
| E2E-UJ-002 workflow demos | dashboard buttons, CLI demo/fault | Journey runner | 2 PNGs + trace + Allure result |
| E2E-UJ-003 gate/metrics | dashboard gate, `results/final/run_export.json` | Journey runner + Runs & metrics + Evidence | 3 PNGs + trace + Allure result |
| E2E-UJ-004 regression compare | dashboard compare controls, regression exports | Regression compare | 2 PNGs + trace + Allure result |

## 32. Recommended verification stack

1. **Current source-of-truth stack:** pytest + probe + scenario suite + gate + regression compare + Markdown/JSON evidence + Phase 5 Streamlit dashboard/Playwright E2E/Allure evidence — verified locally.
2. **Phase 5 evidence layer implemented:** real dashboard, 4 browser journeys, Allure reports/screenshots/traces and browser verification; use it for demo review.
3. **Phase 6 implemented:** narrated/subtitled journey video + GIF + Allure video result; use `--post-only` to regenerate post-processing from raw chapter clips.
4. **Phase 7 + full multi-role extension implemented:** optional local Ollama live role reports for all five roles + calibrated binary judge; use probe/live tests/live workflow separately from deterministic gate.
5. **Not justified yet:** cloud provider integration or external observability stack.

## 33. Verification gaps and recommendations

| Gap | Evidence | Recommendation |
|---|---|---|
| No cloud provider execution / provider token accounting | local Ollama full five-role live workflow verified; cloud providers/token accounting not implemented | out of scope/NOT VERIFIED unless requested; keep deterministic gate default |
| No persistent sessions/specs | in-memory classes | add persistence + migration tests |
| System `pytest` path broken | system Python lacks pytest module | use `uv run pytest` or fix environment |

## 34. Observed availability summary

| Check | Observed result |
|---|---|
| `python3 --version` | `Python 3.14.4` |
| `uv --version` | `uv 0.11.7` |
| `uv sync` | exit 0, built `codeflow-poc 0.1.0` |
| `uv run pytest -q` | 65 passed, 8 deselected |
| `uv run python scripts/probe_target.py` | 3/3 checks passed |
| Gate | exit 0, final marker printed |
| Regression | baseline 11/11, faulted 10/11, reverted 11/11; compare exits 1/0 |
| Real Playwright E2E | `4 passed in 83.13s`; 4 Allure results passed |
| Allure report/trace verification | single-file + HTTP reports `5 passed (100%)`; Trace Viewer opened |
| Git / GitHub | local `master` pushed to origin https://github.com/jeff-gitcode/codeflow-demo; no PRs |
| Hosted CI | prior workflow_dispatch run 52445057269 passed offline, deterministic-gate, live-smoke; full-live commit d7af360 push run 52496292016 passed offline, deterministic-gate (live-smoke skipped) |
| CodeGraph/PRs | unavailable |
| UI/E2E/report | implemented/verified (Phase 5) |
| Journey video/GIF | 83.072s 1920x1080 H.264/AAC, 12 captions; GIF 1280x720 4 fps 83.0s; verified |
| Live model probe/tests | `4/4` checks; `4 passed in 45.28s` via runner; full five-role live workflow 5/5 role calls, quality all passed; `run_live_workflow.py` completed in 19.29s; Promptfoo `5 passed`/25 assertions/0 failures/0 errors; cloud providers/token accounting and hosted Promptfoo CI NOT VERIFIED |
