---
description: Adapt the CodeFlow deterministic POC template to a target application or POC
argument-hint: <target repo/path, entry point, evidence scope, constraints>
---

Use the `jeff-codeflow-poc-template` skill to adapt the CodeFlow POC template for the target below.

Target inputs:
$ARGUMENTS

Follow the skill workflow exactly:
1. Investigate the target with `jeff-explore-code-skill` before editing; identify real entry points, state/output contracts, side effects, tests, and evidence gaps.
2. Complete linked-spec Step 0 artifacts (`docs/input-requirements.md`, `docs/build-contract.md`, `docs/traceability.md`); record accepted vs out-of-scope layers (Level A gate-only or Level B with explicit approval).
3. Write/review current-state and target-state specs and a human-reviewable implementation plan.
4. Adapt the workflow/spec/quality engine, scenario adapter, gate, regression compare, tests, and evidence docs; replace sample CodeFlow domain/fixtures/docs completely.
5. Preserve deterministic offline gates, human-gate/spec-approval invariants, and evidence honesty (`NOT VERIFIED` for unexecuted items).
6. Update README, UJ/AC/test-matrix, architecture docs, and evidence with observed commands/results only.
7. Run the applicable tests, probe, gate (`== all demo gates passed ==`), and regression compare; report exact results, commit/push/hosted status, and remaining limitations.
