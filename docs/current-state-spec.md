# Current-State Spec — Before Implementation

- **Repository state:** template pack and starter skeleton only; no CodeFlow-specific implementation exists yet.
- **Existing assets:** template pack under `template/` (`rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, `starter/`) and `prompts/generate-system-architecture.md`.
- **Available reference behavior:** starter is a deterministic single-record lookup POC; it provides the target patterns for config, adapter, scenarios, tests, probe, gate, regression compare, and docs/evidence.
- **Known gaps:** no workflow/role models, clarification cards, human gates, spec library, quality coverage, artifact diff, or CodeFlow scenarios.
- **Constraints:** local-only, deterministic, no secrets/real PII, no model/network dependency for the scoped gate.
