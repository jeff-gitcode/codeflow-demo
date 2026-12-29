# Live Model Probe and Calibration — Level B Phase 7

- **Date:** 2026-12-29
- **Scope:** Optional local Ollama model/eval layer on top of the deterministic Phases 0–6 POC.
- **Runtime:** Ollama 0.21.0 at `http://127.0.0.1:11434`; Python 3.14.4.
- **Available local models (observed):** `qwen3:1.7b`, `qwen2.5:7b`, `phi4-mini:latest`, `qwen2.5:3b`, `llama3.2:3b`, `qwen3:4b`, `qwen3-embedding:0.6b`, `openbmb/minicpm5-2b:latest`.
- **Selected defaults:**
  - `POC_LIVE_MODEL=llama3.2:3b` — concise live role report.
  - `POC_LIVE_JUDGE_MODEL=qwen2.5:7b` — structured binary judge, calibrated below.
  - `OLLAMA_URL=http://127.0.0.1:11434`.
- **No cloud model keys or external provider calls are used.**

## Commands and observed results

```bash
uv run python scripts/probe_live_model.py
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
```

| Command | Observed result |
|---|---|
| `uv run python scripts/probe_live_model.py` | **`live model probe: 3/3 checks passed`**; exit `0`; record written to `results/live-model-probe.json` |
| Probe: `ollama_models` | `live=llama3.2:3b; judge=qwen2.5:7b; missing=[]; available=8` |
| Probe: `live_role_report` | `model=llama3.2:3b; duration_s=6.15; chars=1023` |
| Probe: `judge_calibration` | `model=qwen2.5:7b; correct=6/6; accuracy=1.000` |
| `uv run pytest -m live evals/test_live.py -q` | **`3 passed in 30.92s`**; exit `0` |
| `bash scripts/run_live_evals.sh` | probe 3/3; `3 passed in 34.62s`; final line `== all live model gates passed ==`; exit `0` |

Offline default suite remains deterministic: `uv run pytest -q` → `65 passed, 7 deselected`; gate exits `0` with the same deterministic gate marker.

## Judge calibration cases and results

Calibration criterion:

> Users without permission cannot initiate export. Export is restricted to authorized users and denied users receive an explicit message.

The judge is asked to return JSON only: `{"verdict":"pass"|"fail","reason":"..."}` with temperature `0.0` and JSON format mode.

| Case | Expected | Candidate answer summary | qwen2.5:7b verdict | Duration |
|---|---|---|---|---:|
| G1 | pass | Unauthorized users cannot initiate export; explicit error shown | pass | 7.04 s |
| G2 | pass | Export restricted to authorized roles; denied users get message | pass | 4.07 s |
| G3 | pass | Only users with export permission may initiate action | pass | 5.94 s |
| B1 | fail | Export available from list page; no permission mention | fail | 2.85 s |
| B2 | fail | All users can export; no permission check | fail | 2.51 s |
| B3 | fail | Users may click Export; admin reviews later | fail | 2.87 s |

- **qwen2.5:7b:** **6/6 correct, accuracy 1.000**; durations `[7.04, 4.07, 5.94, 2.85, 2.51, 2.87]` s (first call includes model warm-up; mean ≈ 4.21 s). Probe calibration threshold requires `>= 5/6`; observed `6/6`.
- **Rejected as default judge:** `llama3.2:3b` was faster but scored `5/6` in an earlier calibration prototype (false negative on one valid pass answer); retained only for the live role-report path.
- **Live role report (`llama3.2:3b`):** 6.15 s, 1,023 chars; report begins: “I have successfully implemented an export feature in the `src/list` module, allowing authorized users to initiate exports while denying access to unauthorized users…”. This is a real model-generated report for the article-inspired requirement, not a deterministic template.

## Resource and residency observations

`ollama ps` after the probe showed:

```text
NAME          ID              SIZE      PROCESSOR          CONTEXT    UNTIL
qwen2.5:7b    845dbda0ea48    5.4 GB    31%/69% CPU/GPU    4096       4 minutes from now
```

- Observed model residency: 5.4 GB, 31%/69% CPU/GPU split, context 4096 while loaded.
- No cloud provider latency, token/cost accounting, minimum RAM/VRAM, or concurrent multi-model resource behavior was measured — **NOT VERIFIED**.

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `POC_LIVE_MODEL` | `llama3.2:3b` | Local model used for the optional live role report |
| `POC_LIVE_JUDGE_MODEL` | `qwen2.5:7b` | Local model used for the structured binary judge |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama HTTP endpoint |

The deterministic default gate (`uv run pytest -q`, `scripts/run_evals.sh`) does not require Ollama; only marker-`live` tests and the live probe/runner import this optional layer.

## Evidence artifacts

- Probe record: `results/live-model-probe.json` (generated, gitignored; contains checks, role report text, calibration results, `ollama ps` output).
- Live test file: `evals/test_live.py` (3 tests; marker `live`; excluded from default offline pytest).
- Probe script: `scripts/probe_live_model.py`; live runner: `scripts/run_live_evals.sh`; adapter: `src/codeflow_poc/live_model.py`.
- CI live-smoke job is triggered by manual `workflow_dispatch` in `.github/workflows/ci.yml`; hosted live-smoke passed in run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) (offline + deterministic-gate also passed).

## Limits / NOT VERIFIED

- Cloud providers (Codex/Claude/OpenAI/DeepSeek/GLM/Kimi/Qwen), provider token/cost accounting, and full multi-role live workflow execution remain out of scope / **NOT VERIFIED**.
- The live layer is an optional adapter/probe/judge on top of the deterministic engine; it does not replace the deterministic gate or fabricate role artifacts.
- Hosted Ollama CI execution is **NOT VERIFIED**; all observed results above are local.
