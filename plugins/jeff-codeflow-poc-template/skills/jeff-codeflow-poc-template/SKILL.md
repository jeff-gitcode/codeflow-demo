---
name: jeff-codeflow-poc-template
description: Use when adapting the CodeFlow POC template to another target application, workflow, or POC; building a POC from a linked specification; or auditing repo hygiene, deterministic gates, regression compare, evidence, and optional local live-model/full multi-role workflows while preserving honest NOT VERIFIED scope.
---

# CodeFlow POC Template Skill

Adapt this repository's deterministic POC template to a target application, workflow, or POC while preserving its evidence discipline.

## Inputs to establish

- Target repo/path and real entry point (CLI, function, HTTP API, local UI, or job).
- Target type and desired behavior/failure modes to demonstrate.
- Available inputs/outputs/state/artifacts/events/traces and side-effect constraints.
- Evidence scope: Level A gate-only (default) or Level B with approved UI/E2E/report/video/live-model layers.
- Synthetic/redacted fixture rules; no secrets, tokens, real PII, or private URLs.
- Existing files/tests/docs to preserve.

## Workflow

1. **Investigate first** using `jeff-explore-code-skill`: entry points, real call chains, state/output contracts, side effects, dependencies, existing tests/evidence, and gaps. Use CodeGraph or targeted searches; state unavailable tools or Git history explicitly.
2. **Step 0 intake:** create/update `docs/input-requirements.md`, `docs/build-contract.md`, `docs/traceability.md`. Record assumptions/gaps, accepted Level A/B scope, and out-of-scope layers. Stop on genuinely blocking ambiguity.
3. **Specify before coding:** produce/review `docs/current-state-spec.md`, `docs/target-state-spec.md`, `docs/poc-plan.md`, and a human-reviewable implementation plan.
4. **Adapt the seams:** locate the template pack in the source repository's `template/` or the plugin bundle's `../jeff-poc-from-scratch/assets/template/` (ask for it if absent). Copy/adapt `starter/` into the target root and replace the sample CodeFlow domain; reuse/adapt workflow/role catalogs, specification approval/scope logic, quality coverage/metrics, scenario adapter/exact checks, gate, and regression compare. Do not leave sample domain strings behind.
5. **Preserve invariants:** deterministic offline default gate; human confirmation/start gates where applicable; spec changes pending until named human acceptance; product-doc protection; missing evidence marked `missing_evidence`; no hidden config options.
6. **Add verification:** target scenarios, negative controls/faults, regression exports, tests, probe, one-command gate (`RESULTS_DIR=results/final bash scripts/run_evals.sh`), exact success marker, and regression exit semantics (1 regression / 0 no regression).
7. **Document:** update README, `docs/user-journeys/UJ-*.md`, `docs/acceptance-criteria/UJ-*.md`, `docs/test-matrix/traceability.md`, `docs/system-architecture.md` (use `jeff-explore-code-skill` + `prompts/generate-system-architecture.md`), training docs 01–11, and evidence/gate/verification docs with observed results only.
8. **Optional Level B only when approved:** real UI + Playwright E2E + Allure/screenshots/traces, then video/GIF, then local model/live evaluation layers. For optional full multi-role live execution, add an explicit live mode that routes every role node through the approved local model while preserving human-confirmation gates, decision/outcome logic, fault injection, and the deterministic default; record model/duration on prompt snapshots and artifacts; add a probe check, marker-live test, and standalone workflow script that exit 0 only when the workflow completes and quality checks pass; keep generated records ignored. If a dependency/UI/model is unavailable, stop and mark `NOT VERIFIED`; never fabricate.
9. **Audit and hand off:** run the audit checklist, verify Markdown links/tables/fences/placeholders, run the full gate and regression compare, report exact commands/results, commit/push/hosted status, and remaining limitations.

## Required repo hygiene

- Git baseline and clean working tree (or honest non-Git report); `AGENTS.md`/`CLAUDE.md` instructions.
- Template pack/starter isolated under `template/` or outside the POC root; no nested duplicate project.
- Dedicated UJ/AC/test-matrix docs when journeys exist.
- Reusable prompts under `prompts/` and optional plugin/skill bundle when reuse is in scope.
- Every documented env/config option read and enforced or removed, with tests.
- Evidence retention policy recorded; small evidence retained, generated outputs ignored reproducibly.
- CI includes offline tests + probe and applicable smoke job; hosted run marked `NOT VERIFIED` unless observed.

## Guardrails

- Real target calls only in evaluation/E2E paths; no mocked target output in gated tests.
- No fabricated counts, scores, thresholds, screenshots, reports, CI runs, or hosted status.
- Label unexecuted/unavailable/inferred items `NOT VERIFIED`; only claim cloud/provider execution, provider token/cost accounting, or hosted live runs when actually observed.
- Preserve existing user changes/conventions; do not silently drop requirements.
- Keep changes reviewable and phase-scoped with commit hashes/evidence.
