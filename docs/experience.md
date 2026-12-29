# Experience — CodeFlow Workflow POC

This POC demonstrates that a meaningful slice of the article's AI-native delivery workflow can be implemented and verified locally without model calls by default (an optional local Ollama full multi-role live workflow is verified separately):

- A requirement session moves through clarification cards and an explicit start gate into a five-role workflow.
- Human confirmations, reject/retry, upstream returns, Git authorization choices, skip nodes, and termination are modeled as real state transitions with attempt and artifact-version history.
- The specification library keeps formal specs pending until human approval, honors target-path scopes, does not load empty specs, and protects product documents from AI rewrites.
- Quality coverage separates gate, artifact, acceptance, and run-evidence status; metrics and artifact diffs are deterministic.
- The evidence pack records observed commands and outputs (`65` tests, `11/11` scenarios, probe `3/3`, gate exit `0`, faulted compare exit `1`, reverted exit `0`).

Open product questions remain out of scope: real model/provider integration, desktop/H5 UX, shared workspaces, notifications, scheduled tasks/hooks, and real file/Git operations.
