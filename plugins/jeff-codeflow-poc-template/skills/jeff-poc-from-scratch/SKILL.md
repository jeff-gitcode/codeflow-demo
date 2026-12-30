---
name: jeff-poc-from-scratch
description: Use when building a new POC demo repository from scratch from a linked specification with the bundled POC template pack; covers repository hygiene, Step 0 artifacts, phases 0-8, deterministic gates, optional UI/E2E/video/live/Promptfoo layers, evidence, and publication. Not for adapting an existing CodeFlow POC—use jeff-codeflow-poc-template.
---

# POC From-Scratch Builder Skill

Build a new POC demo repository from a linked specification using the POC template pack. Use `jeff-codeflow-poc-template` instead when adapting the existing CodeFlow POC to another target.

## Establish inputs

- Linked specification URL or path (required).
- Target repository destination (required); note whether it is empty or existing.
- Stack constraints, approved dependencies, and offline/local-only policy; default to choose-and-record.
- Evidence scope: Level A gate-only (default), or Level B with explicit approval for real UI/E2E/Allure, video/GIF, local live model/full multi-role workflow, and optional local Promptfoo eval.
- Architecture review URL (defaults to the linked specification URL).
- Evidence retention policy, and existing files/tests/docs to preserve.

## Workflow

1. **Locate and read the template pack before coding:** use the pack bundled with this skill under `assets/template/` and the architecture prompt at `assets/prompts/generate-system-architecture.md` (or `template/` and `prompts/` in the source repository). Read `poc-build-prompt.md`, `rebuild-from-scratch.md` ("Build from linked specification"), `template-adoption-guide.md`, `generate-system-architecture.md`, and `starter/`. If the pack is absent, stop and request it; do not invent its contracts.
2. **Establish repository hygiene first:** initialize Git and record a baseline commit if the target is not a repository; create/update `AGENTS.md` and `CLAUDE.md`; keep the pack outside the generated POC or under an explicit `template/` folder; copy/adapt starter content without leaving a nested duplicate project.
3. **Complete Step 0:** fetch the linked specification and write/update `docs/input-requirements.md`, `docs/build-contract.md`, and `docs/traceability.md`. Label inferred decisions `INFERRED`, report blocking ambiguity before implementation, and record accepted versus out-of-scope layers explicitly.
4. **Specify before implementing:** produce `docs/poc-plan.md`, `docs/current-state-spec.md`, `docs/target-state-spec.md`, `docs/implementation-prompt.md`, and relevant framework/runtime probe notes. Require a human-reviewable plan before code.
5. **Execute phases 0–8 from the build contract:** follow `rebuild-from-scratch.md` and `poc-build-prompt.md`; use `template-adoption-guide.md` to select only layers the target supports. Adapt the generic starter's app, adapter, scenarios, checks, gate, regression compare, tests, and docs, or build a minimal equivalent if the starter structure does not fit, recording the deviation; do not leave sample domain strings or fixtures behind and do not force CodeFlow workflow/role/spec/quality seams onto unrelated targets. In Phase 5, generate/update `docs/system-architecture.md` using the bundled `generate-system-architecture.md`; use `jeff-explore-code-skill` if available. If the `codegraph_explore` MCP tool is absent but the `codegraph` CLI is installed, initialize a local-only index (`codegraph init --local-only -y <repo>`) and run `codegraph explore "<query>" -p <repo>` to ground call paths and dependencies; otherwise perform targeted static inspection. Always record the exact tool/index limitation and mark unavailable checks (CodeGraph MCP, GitNexus, PR/blame) **NOT VERIFIED**. Implement Level B UI/E2E/Allure, video/GIF, and live layers only when approved.
6. **Preserve invariants while extending:** record any newly approved optional layer in `docs/build-contract.md` before implementing it. Keep the deterministic offline gate model-free and green, and exclude optional E2E/live specs from the gate's test config so adding layers cannot change its counts. Preserve human gates, decision/fault logic, specification approval/scope rules, and honest `missing_evidence` handling where applicable. Optional live execution must use an explicit mode routing role nodes through the approved local model while preserving human gates, fault/decision logic, and the deterministic default; add probe checks, marker-live tests, and a full-workflow script, and keep generated records ignored. Optional Promptfoo eval must wrap the real path with a local provider, calibrated assertions, `--no-share`, and generated outputs gitignored. Use cross-platform script invocation in manifests (avoid POSIX `VAR=val cmd` prefixes in npm scripts on Windows; call JS CLI entries rather than shell shims). Optional MCP server or local-agent execution must live in dedicated opt-in scripts that share the same ref-freshness, policy-refusal, human-gate, and fault guards, while the default gate remains single-path CLI and model-free. Never use cloud keys or claim unobserved cloud/hosted runs.
7. **Document and retain evidence:** create `docs/user-journeys/UJ-*.md`, `docs/acceptance-criteria/UJ-*.md`, and `docs/test-matrix/traceability.md` for journeys; update README (status, prerequisites, quick start, UI/evidence, live layer if any, configuration, layout, limits, reuse), training docs when requested, and evidence/gate/verification with observed results only. Record retention policy and commit only small inspectable assets. If slash commands are copied into the generated repo, rewrite pack-relative paths to the external-pack location or installed skill assets so no command instructs reading files absent from that repo.
8. **Verify and publish honestly:** run offline tests, probes, one-command gate (exact final marker `== all demo gates passed ==`), regression compare exits, applicable E2E/Allure, video/GIF, live probe/tests/full workflow, optional Promptfoo eval/calibration, and Markdown validation. Record exact commands, counts, durations, exits, and artifact paths; mark unexecuted/unavailable/hosted-only items `NOT VERIFIED`. Commit/push only as authorized and report commit hash, remote state, and hosted CI/live-smoke status, including skipped or manual-only jobs.

## Guardrails

- Observed results only: never fabricate counts, scores, thresholds, screenshots, reports, CI runs, hosted status, token/cost accounting, or live results.
- Synthetic/redacted fixtures only; no secrets, tokens, real PII, or private URLs.
- Real target calls only in evaluation/E2E paths; do not mock target outputs in gated tests.
- Preserve existing code/tests/docs and repository conventions; ask one concise question only for genuinely blocking ambiguity.
- Keep the deterministic Level A gate as the default; additional layers are opt-in and must not weaken it.
- **Generated-repo reproducibility:** declare every external CLI/runtime invoked by CI or the gate in the target's manifest and lockfile and install it in CI; never rely on a machine-global binary. CI must expose explicit offline-tests and probe/target steps or jobs alongside the one-command gate.
- **Entry-point truth:** every documented command, package script, and entry path in the generated repo must resolve to an existing file; implement or remove dangling scripts and doc references before publication.
- **Evidence and link hygiene:** commit small inspectable evidence under `results/sample/` or `assets/` while keeping regenerated outputs ignored; if pack docs are retained under `template/`, their links must resolve from the repo root or be marked as external-pack references without blanket Markdown-validator exclusions.
