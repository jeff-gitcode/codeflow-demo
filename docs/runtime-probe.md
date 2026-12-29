# Runtime Probe — CodeFlow Workflow POC

| Probe | Observed | Notes |
|---|---|---|
| Python version | `Python 3.14.4` | `.python-version` = `3.14`; `requires-python >=3.12` |
| uv | `uv 0.11.7` | `uv sync` built package and created lockfile |
| Test runner | `pytest 9.2.0` | Installed via uv dev dependency group |
| Offline dependency | None | Standard library runtime only |
| Model runtime | Not used | No Ollama/cloud/API calls; `token_usage=not_measured` |
| Network at test time | Not required | Tests/scenarios run offline after dependency sync |
| Test run time | `65 passed, 4 deselected in 11.59s` | Single local run |
| Gate run time | `65 passed, 4 deselected in 11.67s` (gate test step) | Gate also ran probe + 11 scenarios |

Limits: native Windows, CPU-only variants, minimum RAM/VRAM, hosted CI, and model-backed variants are **NOT VERIFIED**.
