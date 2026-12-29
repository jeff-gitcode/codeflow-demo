# 04 — Installation

```bash
cd /mnt/d/dev/codeflow-demo
uv sync
```

- `uv sync` reads `pyproject.toml`/`uv.lock`, creates `.venv`, installs `codeflow-poc`, pytest, Playwright, Streamlit, edge-tts, and Pillow dev dependencies. Install Chromium if not already cached: `uv run playwright install chromium`. Ensure `ffmpeg` and `ffprobe` are on PATH for video/GIF evidence; Allure 3 CLI and network access are needed for report/trace and edge-tts narration.
- Optional local config: `cp .env.example .env` (the POC reads environment variables directly; it does not auto-load `.env`).
- Environment variables: `DEMO_MODE` (default `deterministic`), `RESULTS_DIR` (default `results`), `POC_DATA_DIR` (default `data`).
- Verify installation:
  ```bash
  uv run pytest -q
  ```
  Expected observed result: `65 passed, 4 deselected`.
