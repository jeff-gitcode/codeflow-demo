# Target-State Spec — CodeFlow Workflow POC

## Scope

A local deterministic Python POC modeling the article's core workflow:

1. Requirement session creation with clarification cards and requirement card.
2. Explicit `确认启动 Super Agent` start gate.
3. Built-in five-role workflow with human confirmations, reject/return paths, Git authorization condition, and delivery closure.
4. Versioned artifacts, prompt snapshots, event timeline, and per-node attempt history.
5. Specification library with three categories, default catalog, scope matching, pending change inbox, human acceptance, version history, and product-doc original-text protection.
6. Deterministic quality coverage (`gate`, `artifact`, `acceptance`, `run_evidence`), local metrics summary, artifact version diff, CLI demo.
7. Deterministic test/scenario/probe/gate/regression evidence with honest NOT VERIFIED/out-of-scope notes.

## Interfaces

- `codeflow_poc.workflows`: role/workflow definitions, asset loading, read-only registry/copy.
- `codeflow_poc.clarifications`: clarification card templates and requirement card.
- `codeflow_poc.specs`: `SpecLibrary`, document/change models, scope matching.
- `codeflow_poc.engine`: `WorkflowSession` state machine and errors.
- `codeflow_poc.quality`: quality coverage, metrics summary, artifact diff.
- `codeflow_poc.cli`: `python -m codeflow_poc demo`.

## Non-goals / assumptions

- No real LLM calls; role execution is deterministic simulation.
- No UI/E2E/report/video; no real file writes or Git commits.
- Spec scope matching is simple documented path matching; no semantic/global search.

## Reference-parity target (Phase 0 decisions, 2026-12-28)

- **D-01 target level (updated 2026-12-28):** Level B approved after completing the Level A baseline. Keep the deterministic CLI/API workflow, specs, evidence, and gate; add Phase 5 UI/Streamlit dashboard + Playwright E2E + Allure/screenshots, Phase 6 narrated/subtitled video + GIF, and Phase 7 live model/eval layers/probes (extended with a full five-role local live workflow). Preserve deterministic gate/evidence honesty throughout.
- **D-02 template pack location:** `rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, and `starter/` were moved into `template/` in Phase 1; links updated.
- **Gap/plan records:** [`docs/gap-analysis-reference-parity.md`](gap-analysis-reference-parity.md) and [`docs/implementation-plan.md`](implementation-plan.md).

