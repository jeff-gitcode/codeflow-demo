# 03 — Architecture (Training Overview)

```mermaid
flowchart LR
    CLI["CLI / demo / scenarios"] --> Engine["WorkflowSession engine"]
    Engine --> Clarify["Clarification cards + requirement card"]
    Engine --> Workflow["WorkflowDefinition + WorkflowRegistry"]
    Engine --> Roles["RoleDefinition catalog"]
    Engine --> Specs["SpecLibrary"]
    Engine --> Quality["Quality coverage + metrics + diff"]
    Engine --> Artifacts["Artifacts / prompt snapshots / events"]
    Scenarios["evals/ scenarios + adapter"] --> Engine
    Scripts["probe / gate / regression scripts"] --> Scenarios
    Data["data/*.json"] --> Workflow
    Data --> Roles
    Data --> Specs
```

- **Inputs:** requirement text, target path, clarification answers, start confirmation, human approvals/returns/authorization choices, specification changes.
- **Core state:** per-node status and attempts, session state, artifact versions, prompt snapshots, event timeline, current node, Git authorization decision.
- **Outputs:** completed/terminated session state, artifacts/version diff, quality coverage (`gate`, `artifact`, `acceptance`, `run_evidence`), metrics summary, scenario pass/fail exports.
- **Level B surface (Phase 5):** `ui/app.py` Streamlit dashboard invokes real local subprocesses; `tests/e2e/` drives 4 real browser journeys via Playwright; Allure evidence/report verification scripts and screenshots are under `assets/screenshots/`.
- **Deep dive:** [`docs/system-architecture.md`](system-architecture.md).
