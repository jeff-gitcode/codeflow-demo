# POC Plan — CodeFlow Workflow POC

- **Goal:** demonstrate the article's human-gated, five-role AI-native delivery workflow as a deterministic, verifiable local POC.
- **Milestones:**
  1. Step 0 requirements/build contract/traceability (this pack).
  2. Core data catalogs + workflow/role/spec models.
  3. Workflow session engine: clarification gate, start gate, human confirmations, rework/upstream returns, Git authorization, skip/termination.
  4. Specification library approval/scope rules.
  5. Quality coverage, metrics, artifact diff, CLI.
  6. Scenarios, tests, probe, gate, regression compare, evidence docs.
- **Acceptance gates:** offline tests, target probe, one-command gate, regression faulted exit 1 / reverted exit 0.
- **Limits:** deterministic simulation only; no real model execution, desktop/mobile UI, real file/Git writes, or shared hosting.
