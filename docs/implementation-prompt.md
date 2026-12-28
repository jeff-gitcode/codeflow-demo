# Implementation Prompt — CodeFlow Workflow POC

Use `template/poc-build-prompt.md` and this repository's pack to implement the scoped POC:

- Build the Python package `src/codeflow_poc/` with workflow/role catalogs, clarification cards, spec library, workflow session engine, quality coverage, metrics, artifact diff, and CLI demo.
- Add `data/roles.json`, `data/workflow_general_ai_team.json`, and `data/spec_catalog.json` with synthetic, deterministic definitions.
- Add scenarios `S1`–`S11` covering the requirements in `docs/traceability.md`, offline tests, target probe, gate script, and regression compare.
- Do not call external models or networks; label all role/artifact outputs as deterministic POC simulation.
- Follow evidence rules: observed results only, mark unexecuted/out-of-scope items NOT VERIFIED, validate Markdown, and record exact commands/exit codes in docs.
