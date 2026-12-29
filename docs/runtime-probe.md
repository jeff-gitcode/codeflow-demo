# Runtime Probe — CodeFlow Workflow POC

| Probe | Observed | Notes |
|---|---|---|
| Python version | `Python 3.14.4` | `.python-version` = `3.14`; `requires-python >=3.12` |
| uv | `uv 0.11.7` | `uv sync` built package and created lockfile |
| Test runner | `pytest 9.2.0` | Installed via uv dev dependency group |
| Offline dependency | None | Standard library runtime only |
| Model runtime | Optional local Ollama layer | Deterministic core uses no model calls (`token_usage=not_measured`); Phase 7 local Ollama llama3.2:3b + qwen2.5:7b verified; cloud providers NOT VERIFIED |
| Network at test time | Not required for offline deterministic tests | Optional Phase 7 Ollama layer is local HTTP; edge-tts/Allure trace viewer and hosted CI need network |
| Test run time | `65 passed, 7 deselected in 13.92s` | Single local run; 4 e2e + 3 live deselected |
| Gate run time | `65 passed, 7 deselected in 12.53s` (gate test step) | Gate also ran probe + 11 scenarios |
| Live model probe | `3/3 checks passed`; role report 6.15s/1023 chars; judge 6/6 accuracy 1.000 | `llama3.2:3b` role report; `qwen2.5:7b` judge; `ollama ps` observed 5.4 GB / 31% CPU / 69% GPU |
| Live model tests | `3 passed in 30.92s` (live runner `3 passed in 34.62s`) | marker `live`; excluded from default offline pytest |

Limits: native Windows, CPU-only variants, minimum RAM/VRAM, cloud model providers, hosted browser E2E/video jobs, and full multi-role live execution are **NOT VERIFIED**. Hosted CI (offline/deterministic-gate/live-smoke) passed run 52445057269.
