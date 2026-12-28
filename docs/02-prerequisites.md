# 02 — Prerequisites

| Requirement | Verified / minimum | Notes |
|---|---|---|
| OS | Linux/WSL2 (observed) | Native Windows/macOS **NOT VERIFIED** |
| Python | 3.12+ required; 3.14.4 verified | `.python-version` = `3.14` |
| Package manager | uv 0.11.7 verified | `uv sync` creates `.venv` and installs dev dependencies |
| Test runner | pytest 9.2.0 | Installed via `[dependency-groups] dev` |
| Model runtime | Not required | Deterministic simulator; no Ollama/cloud/API calls |
| Network at runtime | Not required after `uv sync` | Source article was fetched once during Step 0; not needed to run tests |
