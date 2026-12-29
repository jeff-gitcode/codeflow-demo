# Traceability — CodeFlow Workflow POC

| Requirement | Scenarios | Tests / checks | Evidence |
|---|---|---|---|
| FR-01 clarification cards + requirement card | S1, S2 | `tests/test_clarifications.py`, `tests/test_engine.py` | `docs/evidence.md`, `docs/gate-report.md` |
| FR-02 explicit start confirmation gate | S2 | `tests/test_engine.py::test_confirm_start_requires_exact_phrase` | `docs/evidence.md` |
| FR-03 five roles and built-in workflow | S1 | `tests/test_workflows.py`, `scripts/probe_target.py` | `docs/evidence.md`, `docs/system-architecture.md` |
| FR-04 prompt snapshots/artifacts/events/attempts | S1, S3, S8 | `tests/test_engine.py`, `tests/test_quality.py` | `docs/evidence.md` |
| FR-05 human confirmation gate | S1, S2, S4 | `tests/test_engine.py` | `docs/evidence.md` |
| FR-06 rework/return upstream/attempt preservation | S3, S4, S8 | `tests/test_engine.py` | `docs/evidence.md` |
| FR-07 Git authorization condition choices | S1, S5 | `tests/test_engine.py` | `docs/evidence.md` |
| FR-08 skip node and terminate semantics | S9, S10 | `tests/test_engine.py` | `docs/evidence.md` |
| FR-09 spec catalog, empty docs, scope matching | S6 | `tests/test_specs.py` | `docs/evidence.md` |
| FR-10 spec approval, versions, product doc protection | S6, S7 | `tests/test_specs.py` | `docs/evidence.md` |
| FR-11 quality coverage and local metrics | S1, S5, S10 | `tests/test_quality.py`, `tests/test_engine.py` | `docs/gate-report.md` |
| FR-12 artifact version diff | S8 | `tests/test_quality.py` | `docs/evidence.md` |
| FR-13 read-only builtin workflow + custom copy | S11 | `tests/test_workflows.py` | `docs/evidence.md` |
| Gate/probe/regression contract | All | `scripts/run_evals.sh`, `scripts/probe_target.py`, `scripts/compare_runs.py` | `docs/evidence.md`, `docs/gate-report.md` |

## Reference-parity plan traceability

Gap analysis: [`docs/gap-analysis-reference-parity.md`](gap-analysis-reference-parity.md). Implementation plan: [`docs/implementation-plan.md`](implementation-plan.md).

| Plan item | Gap IDs | Scope | Verification / evidence |
|---|---|---|---|
| P-00 Baseline and decisions | G-01, G-02, D-01, D-02 | Git baseline, AGENTS/CLAUDE, scope decision | Git status/commit, gate output, decision record |
| P-01 Repo hygiene/config | G-03, G-04, G-17 | Pack/starter layout, `DEMO_MODE`, `TargetOutput`, retention policy | Link validation, config tests, pytest, gate |
| P-02 Documentation structure/depth | G-05, G-06, G-07 | UJ/AC/test-matrix docs, README/system architecture expansion | Link/table/fence validation, UJ coverage matrix, gate |
| P-03 Reusable assets | G-08 | Prompt set + plugin/skill bundle + reuse docs | Prompt/manifest validation, README links |
| P-04 Evidence, tests, CI | G-14, G-15, G-16 | Retained evidence policy, tests, CI smoke skeleton | pytest/gate, YAML validation, hosted status |
| P-05 UI/E2E/report (Level B) | G-09, G-10, G-11 | Real dashboard, Playwright journeys, Allure/screenshots/traces | E2E output, browser-verified report, trace/screenshots |
| P-06 Video/GIF (Level B) | G-12 | Walkthrough video/GIF, captions, README evidence | ffprobe/frame/audio checks, GIF checks |
| P-07 Live models/eval layers (Level B) | G-13 | Model adapter/probes/optional suites + full five-role live workflow | Probe `4/4`, judge 6/6, live tests `4 passed`, workflow completed 5 calls/quality all passed, deterministic gate retained |
| P-08 Final verification | All | Architecture refresh, evidence/traceability, commit/push state | Full gate, regression compare, Markdown validation, clean tree |

## Journey / acceptance traceability

Dedicated UJ-001–UJ-008 journeys, acceptance criteria, scenario/test mappings, and observed verification results are consolidated in [`docs/test-matrix/traceability.md`](test-matrix/traceability.md). Architecture-level summaries remain in [`docs/system-architecture.md`](system-architecture.md) Part III.

