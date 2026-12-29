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
- **Level B video/GIF (Phase 6):** `src/codeflow_poc/journey_video.py` + `scripts/journey_evidence_video.py` record dashboard/Allure/gallery chapters, synthesize narration/captions, mux/verify media, and produce the committed GIF preview.
- **Level B live model/eval layer (Phase 7 + full multi-role extension):** `src/codeflow_poc/live_model.py`, `scripts/probe_live_model.py`, `scripts/run_live_workflow.py`, `scripts/run_live_evals.sh`, and `evals/test_live.py` provide optional local Ollama live role reports (all five roles via `WorkflowSession(execution_mode="live")`), a calibrated binary judge, and full-workflow probe/tests; deterministic gate remains model-free.
- **Optional Promptfoo eval:** `evals/promptfoo/` plus `scripts/run_promptfoo_eval.sh` wrap `run_live_role_report` in a Python provider with five role cases, shared/role assertions, and echo-provider assertion calibration; observed `5 passed (100%)` with 25 assertions.
- **Deep dive:** [`docs/system-architecture.md`](system-architecture.md).
