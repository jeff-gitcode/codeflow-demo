# Lessons Learned — CodeFlow Workflow POC

1. **source host article access:** direct GET returned a verification page; a mobile user-agent fetch returned the full article. Record the retrieval method and date for provenance.
2. **Scoped simulation is safer than pretending:** the article describes a full AI/desktop product; the POC keeps the verifiable orchestration invariants (clarification, human gates, rework, spec approval, evidence) and labels role outputs as deterministic simulation.
3. **State transitions need explicit tests:** during implementation, `reject_current` re-executed a node but needed an explicit `SessionState.WAITING_CONFIRMATION` update; a unit test now covers rejection/re-run while waiting.
4. **Human gates are easy to accidentally bypass:** start requires resolved clarification cards plus the exact phrase `确认启动 Super Agent`; tests cover both failure modes and invalid skip-node configuration.
5. **Missing evidence must not look like success:** the `missing_test_evidence` fault is intentionally caught by the negative control and by the regression compare (`S1` pass→fail); quality coverage reports `missing_evidence` instead of passing.
6. **Specifications need human approval:** pending changes leave active documents untouched; version/history only change after a named human reviewer accepts; product docs reject AI rewrites.
7. **Reduce scope honestly:** UI/E2E/report/video and real model execution are explicitly marked out of scope and NOT VERIFIED rather than mocked.
