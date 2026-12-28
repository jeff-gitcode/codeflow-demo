# CodeFlow Workflow POC — Deterministic Local Demo

A local, deterministic proof-of-concept of the human-gated five-role delivery workflow described in the source specification:

- **Source article:** [linked CodeFlow product/workflow article](linked CodeFlow product/workflow article)
- **Scope:** requirement clarification + explicit start gate + five-role workflow + rework/return/retry + Git authorization condition + specification approval/scope rules + artifact/evidence/quality metrics, implemented as a deterministic CLI/API simulator.
- **Simulation boundary:** no real LLM/model calls, no real file edits or Git commits, no desktop/mobile UI. Role outputs and prompt snapshots are deterministic POC artifacts (`deterministic-simulator`).

## Architecture

```mermaid
flowchart LR
    CLI["CLI: codeflow_poc"] --> Engine["WorkflowSession engine"]
    Scen["evals: scenarios + adapter"] --> Engine
    Scripts["scripts: probe / gate / regression"] --> Scen
    Engine --> Clar["Clarification cards + requirement card"]
    Engine --> Workflow["WorkflowDefinition + WorkflowRegistry"]
    Engine --> Roles["RoleDefinition catalog"]
    Engine --> Specs["SpecLibrary: approval + scope + product protection"]
    Engine --> Quality["Quality coverage + metrics + artifact diff"]
    Engine --> Evidence["Artifacts + prompt snapshots + event timeline"]
    Data["data/*.json"] --> Workflow
    Data --> Roles
    Data --> Specs
```

Built-in workflow path: requirement analysis (PM, human confirm) → development (Tech) → code review (Review; reject returns to development) → integration test (E2E, human confirm; reject returns to development) → local Git authorization condition (`authorize_commit` / `verify_only`) → delivery closure (Delivery, human confirm) → end.

Deep dive: [`docs/system-architecture.md`](docs/system-architecture.md).

## Status and verification

Observed locally on 2026-12-28 in WSL2 Linux with Python 3.14.4, uv 0.11.7, pytest 9.2.0:

| Gate / check | Observed result | Status |
|---|---|---|
| Offline + scenario tests (`uv run pytest -q`) | `60 passed in 2.00s` | PASS |
| Scenario suite (`evals/` S1–S11 + negative control + smoke) | 11/11 scenarios; negative control fails S1 with fault; smoke passes | PASS |
| Target probe (`scripts/probe_target.py`) | `3/3 checks passed` | PASS |
| One-command gate (`scripts/run_evals.sh`) | exit `0`; final line `== all demo gates passed ==`; suite 11/11 | PASS |
| Regression compare | faulted `10/11` exit `1` (`S1` pass→fail); reverted `11/11` exit `0` | PASS |
| CLI demo (`python -m codeflow_poc demo`) | completed; quality all passed; 5 artifacts; 5 prompt snapshots; 30 events; token usage `not_measured` | PASS |
| Hosted GitHub Actions CI | workflow skeleton only; no hosted run observed | **NOT VERIFIED** |
| UI/E2E/report/video/GIF, real model runtime, real file/Git ops | out of scope for this POC | NOT APPLICABLE |

Full commands/outputs: [`docs/evidence.md`](docs/evidence.md), [`docs/gate-report.md`](docs/gate-report.md), [`docs/verification.md`](docs/verification.md).

## Prerequisites

| Requirement | Verified / minimum | Notes |
|---|---|---|
| OS | WSL2/Linux verified | Other OS variants **NOT VERIFIED** |
| Python | 3.12+ required; 3.14.4 verified | `.python-version` = `3.14` |
| uv | 0.11.7 verified | `uv sync` creates `.venv` and installs dev deps |
| pytest | 9.2.0 | Installed via `[dependency-groups] dev` |
| Model runtime | Not required | Deterministic local simulator only |

## Quick start

```bash
cd /mnt/d/dev/codeflow-demo
uv sync
uv run python -m codeflow_poc specs
uv run python -m codeflow_poc demo
uv run pytest -q
uv run python scripts/probe_target.py
RESULTS_DIR=results/final bash scripts/run_evals.sh
```

Regression demo:

```bash
uv run python scripts/prepare_regression_demo.py
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json
# exit 1 expected: S1 pass_to_fail
uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json
# exit 0 expected: no regression
```

Fault-injected demo:

```bash
uv run python -m codeflow_poc demo --fault missing_test_evidence
# quality shows acceptance:missing_evidence and run_evidence:missing_evidence
```

## How it works

- `WorkflowSession` (`src/codeflow_poc/engine.py`) drives clarification, start gate, role/condition nodes, human approvals, reject/rerun, return-upstream, Git authorization, skip nodes, termination, artifact versions, prompt snapshots, and event timeline.
- `SpecLibrary` (`src/codeflow_poc/specs.py`) holds 8 default constraint docs + 3 default architecture docs as empty/pending (not loaded). AI proposals enter a pending change inbox; a named human accept updates content/version/scope; product docs preserve original text and block AI rewrites.
- `quality_coverage` (`src/codeflow_poc/quality.py`) reports `gate`, `artifact`, `acceptance`, `run_evidence` as `passed` / `failed` / `missing_evidence` / `not_evaluated`; `metrics_summary` includes deterministic counts and reports `token_usage = not_measured`.
- `evals/` drives the real engine through 11 deterministic scenarios and exact-output checks; `tests/` adds 47 unit/API tests; scripts add probe/gate/regression evidence.

### Scenarios

| ID | Focus | Expected highlight |
|---|---|---|
| S1 | Full happy path | completed; 6-node flow; 5 artifacts; 5 prompt snapshots; all quality passed |
| S2 | Clarification + start gate | unresolved and wrong phrase blocked; exact `确认启动 Super Agent` starts; first node waiting |
| S3 | Code review rejection | dev/review twice; decisions `reject,pass`; completed |
| S4 | Integration-test upstream return | dev/review/integration twice; integration decisions `return_upstream,approve` |
| S5 | Verify-only Git path | completed; `verify_only` in delivery artifact; quality all passed |
| S6 | Spec change approval | initial active 0; pending before accept; human accept v1; scope loaded/excluded |
| S7 | Product doc protection | product import active/original; AI rewrite blocked |
| S8 | Artifact diff | development v1→v2 diff contains feedback + attempt 2 |
| S9 | Termination | current node failed; artifacts preserved; files-not-rolled-back warning |
| S10 | Skip code review | skip recorded; workflow completes; quality all passed |
| S11 | Workflow asset copy | built-in read-only; editable copy; overwrite built-in blocked |

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `DEMO_MODE` | `deterministic` | Documented deterministic mode; POC is deterministic-only |
| `RESULTS_DIR` | `results` | Output directory used by gate/export tooling |
| `POC_DATA_DIR` | `data` | Directory for `roles.json`, workflow JSON, `spec_catalog.json` |

## Repository layout

```text
codeflow-demo/
  README.md
  pyproject.toml / uv.lock / .python-version / .env.example
  .github/workflows/ci.yml          # skeleton; hosted run NOT VERIFIED
  data/
    roles.json
    workflow_general_ai_team.json
    spec_catalog.json
  src/codeflow_poc/
    engine.py  workflows.py  clarifications.py  specs.py
    quality.py  faults.py  compare.py  demo.py  cli.py  config.py
  evals/                            # scenarios S1-S11, adapter, checks, runner, tests
  tests/                            # 47 unit/API tests
  scripts/                          # probe, gate, suite export, regression prep/compare
  docs/                             # requirements, build contract, evidence, training, architecture
  prompts/generate-system-architecture.md
  template/                         # reusable template pack
    rebuild-from-scratch.md
    template-adoption-guide.md
    poc-build-prompt.md
    starter/                        # reusable minimal deterministic starter skeleton
```

## Limits, risks, and NOT VERIFIED items

- Real model/provider execution (Codex/Claude/OpenAI/DeepSeek/GLM/Kimi/Qwen), AI-generated code/artifacts, and token/cost accounting are **NOT VERIFIED** / out of scope.
- Desktop Electron app, mobile H5, shared workspaces, notifications, scheduled tasks, completion hooks, update/migration, real Skills/MCP registry/tool execution, DORA/eval dashboards are out of scope.
- Real file edits, real Git commits/rollback, UI/browser E2E/Allure report/video/GIF are out of scope.
- POC state is in-memory; no persistence layer.
- Local Git baseline exists on `master`; no remote is configured and no push has been performed.
- Hosted CI remains **NOT VERIFIED** until a real workflow run is observed.

## Documentation index

- [Input requirements](docs/input-requirements.md) · [Build contract](docs/build-contract.md) · [Traceability](docs/traceability.md)

- Planning: [Reference-parity gap analysis](docs/gap-analysis-reference-parity.md) · [Implementation plan](docs/implementation-plan.md)
- [System architecture (Parts I–IV)](docs/system-architecture.md)
- [Evidence](docs/evidence.md) · [Gate report](docs/gate-report.md) · [Verification matrix](docs/verification.md) · [Demo runbook](docs/demo-runbook.md)
- Training docs: [01 Overview](docs/01-overview.md) · [02 Prerequisites](docs/02-prerequisites.md) · [03 Architecture](docs/03-architecture.md) · [04 Installation](docs/04-installation.md) · [05 User guide](docs/05-user-guide.md) · [06 Demo scenarios](docs/06-demo-scenarios.md) · [07 Hands-on labs](docs/07-hands-on-labs.md) · [08 Verification](docs/08-verification.md) · [09 Troubleshooting](docs/09-troubleshooting.md) · [10 FAQ](docs/10-faq.md) · [11 Quality checklist](docs/11-quality-checklist.md)
- Spec/plan docs: [POC plan](docs/poc-plan.md) · [Current state spec](docs/current-state-spec.md) · [Target state spec](docs/target-state-spec.md) · [Implementation prompt](docs/implementation-prompt.md) · [Framework notes](docs/framework-notes.md) · [Runtime probe](docs/runtime-probe.md) · [Lessons learned](docs/lessons-learned.md) · [Experience](docs/experience.md)
- Template pack used to build this POC: [rebuild-from-scratch.md](template/rebuild-from-scratch.md) · [template-adoption-guide.md](template/template-adoption-guide.md) · [poc-build-prompt.md](template/poc-build-prompt.md) · [system architecture prompt](prompts/generate-system-architecture.md) · [starter/](template/starter/)
