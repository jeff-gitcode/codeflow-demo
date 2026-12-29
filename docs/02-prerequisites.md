# 02 — Prerequisites

| Requirement | Verified / minimum | Notes |
|---|---|---|
| OS | Linux/WSL2 (observed) | Native Windows/macOS **NOT VERIFIED** |
| Python | 3.12+ required; 3.14.4 verified | `.python-version` = `3.14` |
| Package manager | uv 0.11.7 verified | `uv sync` creates `.venv` and installs dev dependencies |
| Test runner | pytest 9.2.0 | Installed via `[dependency-groups] dev` |
| Model runtime | Optional local Ollama 0.21.0 | Deterministic phases/gate need no model; live probe/tests/full five-role workflow require Ollama with `llama3.2:3b` + `qwen2.5:7b` at `OLLAMA_URL`; no cloud keys |
| Promptfoo eval (optional) | Promptfoo `0.128.0`; Node `24.22.3` verified | Optional local live role-report eval; requires Node >=22.22.0 and a separately installed Promptfoo CLI; not part of the Python environment or default gate |
| Network at runtime | Not required for offline tests/gate | Needed for edge-tts narration, Allure trace viewer popup, and hosted CI; optional Ollama live layer is local HTTP |
