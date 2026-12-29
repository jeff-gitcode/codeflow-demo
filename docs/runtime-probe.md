# Runtime Probe — CodeFlow Workflow POC

| Probe | Observed | Notes |
|---|---|---|
| Python version | `Python 3.14.4` | `.python-version` = `3.14`; `requires-python >=3.12` |
| uv | `uv 0.11.7` | `uv sync` built package and created lockfile |
| Test runner | `pytest 9.2.0` | Installed via uv dev dependency group |
| Offline dependency | None | Standard library runtime only |
| Model runtime | Optional local Ollama layer | Deterministic core uses no model calls (`token_usage=not_measured`); local Ollama llama3.2:3b full five-role live workflow + qwen2.5:7b judge verified; cloud providers NOT VERIFIED |
| Network at test time | Not required for offline deterministic tests | Optional Ollama live layer is local HTTP; edge-tts/Allure trace viewer and hosted CI need network |
| Test run time | `65 passed, 8 deselected in 14.57s` | Single local run; 4 e2e + 4 live deselected |
| Gate run time | `65 passed, 8 deselected in 11.89s` (gate test step) | Gate also ran probe + 11 scenarios |
| Live model probe | `4/4 checks passed`; role report 2.42s/814 chars; judge 6/6 accuracy 1.000; live workflow 5 role calls/12.16s quality all passed | `llama3.2:3b` live role reports; `qwen2.5:7b` judge; `ollama ps` observed 5.4 GB / 31% CPU / 69% GPU |
| Live model tests | `4 passed in 40.03s` direct (live runner `4 passed in 45.28s`) | marker `live`; excluded from default offline pytest |
| Full live workflow | `completed`; 5 live calls; 19.29s; 5 artifacts; quality all passed | `scripts/run_live_workflow.py --model llama3.2:3b`; record `results/live-workflow.json` |
| Promptfoo live role eval | `5 passed (100%)`; 25 assertions; 0 failed/0 errors; calibration `1 passed / 4 failed` (expected known-bad) | Promptfoo `0.128.0`, Node `24.22.3`, Ollama `llama3.2:3b`; `results/promptfoo/eval.json` |

Limits: native Windows, CPU-only variants, minimum RAM/VRAM, cloud model providers/provider token accounting, and hosted browser E2E/video jobs are **NOT VERIFIED**. Hosted CI run 52445057269 passed offline/deterministic-gate/live-smoke for the prior revision; full-live commit `d7af360` push run 52496292016 passed offline/deterministic-gate, with live-smoke skipped (hosted live-smoke for this commit NOT VERIFIED).
