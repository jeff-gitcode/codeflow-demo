# Gate Report — CodeFlow Workflow POC

| Gate | Criteria | Observed outcome | Status |
|---|---|---|---|
| Offline + scenario tests | `uv run pytest -q` exits `0` | `60 passed in 2.00s` | PASS |
| Target probe | workflow assets, start gate, happy flow checks pass | `3/3 checks passed`; exit `0` | PASS |
| Deterministic scenario suite | 11/11 scenarios pass | 11/11 passed; exit `0` | PASS |
| One-command gate | exit `0`; final line exactly `== all demo gates passed ==` | exit `0`; exact final line observed; suite 11/11 | PASS |
| Regression faulted compare | exit `1` on regression | 1 regression (`S1`, `pass_to_fail`); exit `1` | PASS |
| Regression reverted compare | exit `0` with no regression | `OK: no regression`; exit `0` | PASS |
| Optional UI/E2E/report/video | only if in evidence scope | out of scope per `docs/build-contract.md` | NOT APPLICABLE |
| Hosted CI | only if executed | workflow skeleton authored; no hosted run observed | NOT VERIFIED |

Commands and observed outputs are recorded in [`docs/evidence.md`](evidence.md).
