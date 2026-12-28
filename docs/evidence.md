# Evidence — CodeFlow Workflow POC

- **Specification:** linked CodeFlow product/workflow article (title: linked CodeFlow product/workflow article)
- **Retrieved:** 2026-12-28 (UTC); direct desktop fetch returned a source host verification page, mobile user-agent fetch returned the article HTML used for extraction.
- **Observed environment:** Linux/WSL2, Python 3.14.4, uv 0.11.7, pytest 9.2.0.
- **Simulation boundary:** deterministic POC; no real LLM/model runtime, network model calls, real file edits, or real Git commits are performed.

## Observed commands and results

| Check | Command | Observed result |
|---|---|---|
| Dependency sync | `uv sync` | Exit `0`; built package `codeflow-poc 0.1.0`; installed pytest and dependencies |
| Offline + scenario tests | `uv run pytest -q` | `58 passed in 1.66s`; exit `0` |
| Collected test count | `uv run pytest --collect-only -q` | `58 tests collected` (12 e2e param/negative entries, 1 smoke, 45 unit/API tests) |
| Target readiness probe | `uv run python scripts/probe_target.py` | `target probe: 3/3 checks passed`; exit `0` |
| One-command gate | `RESULTS_DIR=results/final bash scripts/run_evals.sh` | Exit `0`; final line `== all demo gates passed ==` |
| Gate offline step | inside gate | `58 passed in 1.15s` |
| Gate probe step | inside gate | `target probe: 3/3 checks passed` |
| Gate scenario step | inside gate | `11/11 passed`; export `results/final/run_export.json` |
| Regression exports | `uv run python scripts/prepare_regression_demo.py` | `baseline: 11/11 passed`, `faulted: 10/11 passed`, `reverted: 11/11 passed`; exit `0` |
| Faulted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/faulted.json` | `REGRESSION: 1 scenario(s) regressed (tolerance=0.05)` (`S1`, `pass_to_fail`); exit `1` |
| Reverted compare | `uv run python scripts/compare_runs.py results/regression-demo/baseline.json results/regression-demo/reverted.json` | `OK: no regression (tolerance=0.05)`; exit `0` |
| CLI demo | `uv run python -m codeflow_poc demo` | Exit `0`; `status=completed`; `quality=gate:passed,artifact:passed,acceptance:passed,run_evidence:passed`; `artifacts=5`; `prompt_snapshots=5`; `events=30`; `token_usage=not_measured (deterministic simulator; no model calls)` |
| CLI specs | `uv run python -m codeflow_poc specs` | Exit `0`; `constraints=8`, `architecture=3`, `product=0`; `active=[]`; `pending_empty=11` |

## Test inventory

| Test file | Tests | Focus |
|---|---:|---|
| `evals/test_e2e.py` | 12 | 11 deterministic scenarios + missing-test-evidence negative control |
| `evals/test_smoke.py` | 1 | Fast happy-path smoke check |
| `tests/test_engine.py` | 15 | Gates, rework, upstream return, Git authorization, skip, terminate, fault |
| `tests/test_workflows.py` | 5 | Role/workflow catalog, validation, read-only registry/copy |
| `tests/test_specs.py` | 7 | Catalog, approval/versioning, rejection, scope, product protection |
| `tests/test_quality.py` | 5 | Quality coverage, metrics, artifact diff, termination |
| `tests/test_compare.py` | 5 | Regression compare semantics |
| `tests/test_clarifications.py` | 2 | Requirement/clarification cards |
| `tests/test_cli.py` | 4 | CLI demo/fault/specs/usage |
| `tests/test_config.py` | 2 | Environment-driven settings |
| **Total** | **58** | |

## NOT VERIFIED / not applicable

- Hosted GitHub Actions run (`.github/workflows/ci.yml` is a skeleton): **NOT VERIFIED**.
- Real model/provider execution (Codex, Claude, GPT, DeepSeek, GLM, Kimi, Qwen), token/cost accounting, and real AI-generated code: **NOT VERIFIED** / out of scope.
- Desktop/mobile UI, shared workspace, notifications, scheduled tasks, completion hooks, update/migration, real Skills/MCP registry, real file writes/Git commits: out of scope.
- UI/browser E2E/report/video/GIF evidence layers: out of scope (gate-only evidence scope).
