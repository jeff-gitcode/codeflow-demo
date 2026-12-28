# Verification Matrix — CodeFlow Workflow POC

| Layer | Applicable? | Implementation | Observed verification |
|---|---|---|---|
| Unit/API tests | Yes | `tests/` (47 tests) | Pass as part of the 60-test run |
| Deterministic end-to-end scenarios | Yes | `evals/scenarios.py`, `evals/adapter.py`, `evals/test_e2e.py` | 11 scenarios + 1 negative control pass |
| Smoke | Yes | `evals/test_smoke.py` | 1 test passes |
| Target readiness probe | Yes | `scripts/probe_target.py` | 3/3 checks pass |
| One-command gate | Yes | `scripts/run_evals.sh` | exit `0`; final marker printed; 11/11 suite |
| Regression compare | Yes | `scripts/prepare_regression_demo.py`, `scripts/compare_runs.py` | faulted exit `1`, reverted exit `0` |
| Model/evaluator calibration | No | No LLM runtime; deterministic checks only | Not applicable |
| Trajectory/component/conversational eval layers | No | No real LLM trace/span target | Not applicable |
| UI/browser E2E/report | No | Out of scope; CLI/API POC only | Not applicable |
| Video/GIF | No | Out of scope | Not applicable |
| Hosted CI | Skeleton only | `.github/workflows/ci.yml` | **NOT VERIFIED** |

Command-level evidence: [`docs/evidence.md`](evidence.md). Gate mapping: [`docs/gate-report.md`](gate-report.md).
