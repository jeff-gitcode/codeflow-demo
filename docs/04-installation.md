# 04 — Installation

```bash
cd /mnt/d/dev/codeflow-demo
uv sync
```

- `uv sync` reads `pyproject.toml`/`uv.lock`, creates `.venv`, installs `codeflow-poc` and pytest.
- Optional local config: `cp .env.example .env` (the POC reads environment variables directly; it does not auto-load `.env`).
- Environment variables: `DEMO_MODE` (default `deterministic`), `RESULTS_DIR` (default `results`), `POC_DATA_DIR` (default `data`).
- Verify installation:
  ```bash
  uv run pytest -q
  ```
  Expected observed result: `65 passed`.
