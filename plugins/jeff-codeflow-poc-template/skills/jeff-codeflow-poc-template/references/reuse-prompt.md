# Copy-paste Reuse Prompt — CodeFlow POC Template

Scope: this prompt reuses/adapts the existing CodeFlow POC template. For building a new POC demo repository from scratch from a linked specification, use `template/poc-build-prompt.md` from the source repository.

```text
Use the jeff-codeflow-poc-template skill to adapt the CodeFlow deterministic POC template to the target below.

TARGET INPUTS
- Target repo/path: <TARGET_REPO_PATH_OR_URL>
- Target entry point/invocation: <CLI | FUNCTION | HTTP_API | LOCAL_UI | JOB>
- Target type: <deterministic app | workflow/orchestration POC | LLM app | RAG | tool agent | other>
- Evaluation/evidence goal: <behaviors and failure modes to demonstrate>
- Outputs/state/contracts available: <answer | artifacts | events | specs | trace | none>
- Constraints: <local-only / approved runtime / resource limits / existing conventions>
- Evidence scope: <Level A gate only | Level B + real UI/E2E/report | + video/GIF | + live model/eval layers (including optional full multi-role local live workflow)>
- Fixture/data rules: <synthetic/redacted only; no secrets or real PII>
- Existing code/tests/docs to preserve: <paths/commands>

WORKFLOW
1. Investigate the target with jeff-explore-code-skill before editing; record entry points, call chains, contracts, side effects, tests, and evidence gaps.
2. Complete Step 0 artifacts: docs/input-requirements.md, docs/build-contract.md, docs/traceability.md; record Level A/B scope and out-of-scope layers; stop on genuinely blocking ambiguity.
3. Write/review current-state and target-state specs and a human-reviewable implementation plan before code.
4. Copy/adapt template/starter/ into the target root; replace the sample CodeFlow domain/fixtures/scenarios/checks/docs completely. Reuse/adapt workflow/role/spec/quality seams, scenario adapter, gate, and regression compare.
5. Preserve deterministic offline gates, human-gate/spec-approval invariants, and honest missing-evidence handling.
6. Add target scenarios, negative controls/faults, regression exports, tests, probe, and gate. Run exact commands and record observed outputs. If full multi-role live execution is selected, add an explicit live mode that routes all role nodes through the approved local model, preserves human gates/decisions/faults and the deterministic default, records model/duration on snapshots/artifacts, and adds a probe check, marker-live test, and standalone workflow script; keep generated records ignored.
7. Update README, docs/user-journeys, docs/acceptance-criteria, docs/test-matrix/traceability.md, docs/system-architecture.md (jeff-explore-code-skill + prompts/generate-system-architecture.md), training docs, and evidence docs.
8. Report offline tests, probes, gate (final line == all demo gates passed ==), regression compare exits, optional E2E/report/video/live model/full live workflow results, commit/push/hosted status (including skipped/manual live jobs), and remaining NOT VERIFIED items.

RULES
- Real target calls only in evaluation/E2E paths; no mock outputs in gated tests.
- Synthetic/redacted fixtures only; no secrets, tokens, real PII, or private URLs.
- Never fabricate counts, scores, thresholds, screenshots, reports, CI runs, hosted status, provider token/cost accounting, or live-run results.
- Preserve existing code/tests/docs; ask one concise question only for genuinely blocking ambiguity.
```
