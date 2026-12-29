# Input Requirements — CodeFlow Workflow POC

- **Source reference:** linked CodeFlow product/workflow article (URL and article title intentionally omitted from this repository).
- **Retrieved:** 2026-12-28 (UTC). A source-host verification page blocked the direct fetch; a mobile user-agent fetch returned the article HTML, from which the `js_content` body was extracted.
- **Goal:** build a small, deterministic, local POC of the article's core AI-native delivery workflow: requirement clarification, explicit start gate, five-role workflow, human confirmation/rework gates, specification approval rules, and verifiable run evidence.
- **Users:** developers/reviewers evaluating whether a human-gated multi-role workflow can be modeled and verified locally without real model calls.
- **Primary demo path:** create a requirement session → resolve clarification cards → explicitly confirm start → execute PM/Tech/Review/E2E/Delivery workflow → handle human gates/rework → inspect artifacts, evidence, quality coverage, and git-authorization outcome.

## Scope decision

The article is a product walkthrough, not a formal implementation specification. The POC scope is therefore **inferred and deliberately narrow**:

- **In scope:** a Python CLI/API deterministic workflow engine, built-in five-role workflow definitions, human confirmation/rework/attempt tracking, specification library approval and scope rules, artifact versions/prompt snapshots/event evidence, quality coverage, workflow-asset copy/read-only behavior, artifact version diff, local tests/gate/regression compare.
- **Simulation boundary:** role reports, artifacts, prompt snapshots, and provider/token metrics are deterministic POC simulations, not real LLM execution or real desktop/mobile output.
- **INFERRED decisions:** Level A CLI/API core plus Level B Phase 5 local Streamlit dashboard + Playwright E2E/Allure evidence; no real Git commit; no actual file modifications; scope patterns use simple path matching (`*`, directory prefixes, glob patterns).

## Functional requirements

| ID | Requirement | Article source |
|---|---|---|
| FR-01 | Create a requirement session with candidate clarification cards, recommended options, and a requirement card (plan/phasing/size); unresolved clarifications block start. | Section 3, steps 1–2 |
| FR-02 | Require the explicit human start confirmation phrase `确认启动 Super Agent` after clarifications are resolved; never start automatically. | Sections 1, 3 steps 3, FAQ Q6 |
| FR-03 | Provide the five built-in roles (PM, Tech, Review, E2E, Delivery) and the built-in workflow: requirement analysis (human confirm) → development → code review (return to development on reject) → integration test (human confirm, return to development on reject) → local Git authorization condition → delivery closure (human confirm) → end. | Sections 1, 3 step 4, 5 |
| FR-04 | Each role-node execution records a prompt snapshot, versioned artifact, role report, attempt record, and event-timeline entry. | Sections 3 step 6, 7, 9 |
| FR-05 | Nodes marked for human confirmation must enter `waiting_confirmation`; they advance only after an explicit human approval/choice. | Sections 1, 3 steps 3–5 |
| FR-06 | Reject/rerun current node and return-upstream actions preserve per-node attempt history, increment attempts, and create new artifact versions when rerun. | Section 3 step 5 |
| FR-07 | Local Git authorization is a human condition gate with choices `authorize_commit` or `verify_only`; the decision is recorded in evidence and the delivery artifact. No real Git commit is executed in the POC. | Section 3 step 4, 5 |
| FR-08 | Nodes configured for skipping are marked `skipped`; terminating a session marks the current node failed and records that already-written files are not automatically rolled back (simulation warning). | Section 3 steps 3, 5 |
| FR-09 | The specification library supports three categories (constraints, architecture, product docs), the 8 default constraint docs and 3 default architecture docs, target-path scope matching, and loads only active non-empty documents; empty specs stay pending and are not loaded. | Section 4 |
| FR-10 | AI/system specification changes enter a pending change inbox and never overwrite active specs without explicit human acceptance; versions/history are recorded; product documents preserve original text and reject AI rewrites. | Section 4 |
| FR-11 | Produce local evidence metrics and quality coverage for Gate, Artifact, Acceptance, and Run evidence using statuses `passed`, `failed`, `missing_evidence`, `not_evaluated`; do not pretend missing evidence passed; token usage is reported as not measured because no model calls occur. | Sections 7, 9 |
| FR-12 | Compare two artifact versions for a node and report changed lines (unified diff). | Section 3 step 6, Section 7 |
| FR-13 | Built-in workflow assets are read-only and can be copied to an independently editable custom workflow; overwriting a read-only built-in definition is rejected. | Section 5 |

## Non-functional requirements

- Local-only and offline; Python 3.12+ standard library runtime; `uv` for environment/lockfile; pytest for tests.
- Deterministic outputs for the same inputs; no wall-clock assertions, random IDs in assertions, network calls, or model runtime.
- Synthetic fixtures/data only; no secrets, real personal data, or private URLs.
- All applicable gates must be runnable via one command and verified locally; hosted CI was observed in prior run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) (all 3 jobs) and full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) (`offline` + `deterministic-gate` success; `live-smoke` skipped).
- Evidence and docs must distinguish observed facts from inference and mark unexecuted/unavailable items `NOT VERIFIED`.

## Interfaces and data

- CLI entry point: `uv run python -m codeflow_poc ...`.
- Library entry points: `codeflow_poc.engine.WorkflowSession`, `codeflow_poc.specs.SpecLibrary`, `codeflow_poc.workflows.WorkflowRegistry`.
- Data assets: `data/roles.json`, `data/workflow_general_ai_team.json`, `data/spec_catalog.json`.
- Synthetic fixtures: article-inspired export-permission requirement, seed specs, no real project files.

## Acceptance criteria

- Scenarios `S1`–`S11` pass against the real engine.
- Offline tests and the target probe exit `0`.
- One-command gate exits `0` and prints `== all demo gates passed ==`.
- Faulted regression candidate exits `1`; reverted candidate exits `0`.
- Documentation records exact commands/results and marks out-of-scope items clearly.

## Out of scope

- Cloud/real LLM provider calls (Codex/Claude/OpenAI/DeepSeek/GLM/Kimi/Qwen), provider token/cost accounting, and real AI-generated code edits remain out of scope / NOT VERIFIED. Optional local Ollama uses `llama3.2:3b` for live role reports (including all five roles via `execution_mode="live"`) and `qwen2.5:7b` for a calibrated binary judge.
- Desktop Electron app, web/phone H5 UI, shared workspaces, collaborator templates, notifications (DingTalk/WeCom), scheduled tasks, completion hooks, update/migration flows.
- Actual Skills marketplace, MCP registry/import, tool execution, real model token accounting, DORA/evaluation-experiment dashboards.
- Real local file modifications, real Git commits, rollback of workspace files, visual collaboration canvas/node editing UI.
- Level B Phase 5 includes a local Streamlit dashboard, Playwright browser E2E, and Allure report/screenshot/trace evidence; Phase 6 adds narrated/subtitled journey video/GIF evidence; Phase 7 adds an optional local Ollama live model/judge layer, extended with a full five-role live workflow (`scripts/run_live_workflow.py`).

## Conflicts, gaps, and blocking questions

- The article has no formal API/schema/threshold specification; the scoped implementation above is an `INFERRED` POC contract.
- The article's Chinese UI labels are represented by English API/CLI identifiers except the required confirmation phrase `确认启动 Super Agent`.
- No blocking external question was identified for the scoped deterministic POC; product-level questions (actual model/provider integration, desktop UX, multi-tenant permissions) remain out of scope and NOT VERIFIED.
