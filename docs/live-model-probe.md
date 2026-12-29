# Live Model Probe, Calibration, and Full Multi-Role Live Workflow — Level B Phase 7+

- **Date:** 2026-12-29
- **Scope:** Optional local Ollama model/eval layer on top of the deterministic POC: live role reports, calibrated binary judge, probe/tests, and full five-role live workflow (`WorkflowSession(execution_mode="live")`).
- **Runtime:** Ollama 0.21.0 at `http://127.0.0.1:11434`; Python 3.14.4.
- **Available local models (observed):** `qwen3:1.7b`, `qwen2.5:7b`, `phi4-mini:latest`, `qwen2.5:3b`, `llama3.2:3b`, `qwen3:4b`, `qwen3-embedding:0.6b`, `openbmb/minicpm5-2b:latest`.
- **Selected defaults:**
  - `POC_LIVE_MODEL=llama3.2:3b` — live role reports for all five roles.
  - `POC_LIVE_JUDGE_MODEL=qwen2.5:7b` — structured binary judge, calibrated below.
  - `OLLAMA_URL=http://127.0.0.1:11434`.
- **No cloud model keys or external provider calls are used.**

## Commands and observed results

```bash
uv run python scripts/probe_live_model.py
uv run python scripts/run_live_workflow.py --model llama3.2:3b
uv run pytest -m live evals/test_live.py -q
bash scripts/run_live_evals.sh
```

| Command / check | Observed result |
|---|---|
| `uv run python scripts/probe_live_model.py` | **`live model probe: 4/4 checks passed`**; exit `0`; record written to `results/live-model-probe.json` |
| Probe: `ollama_models` | `live=llama3.2:3b; judge=qwen2.5:7b; missing=[]; available=8` |
| Probe: `live_role_report` | `model=llama3.2:3b; duration_s=2.42; chars=814` |
| Probe: `judge_calibration` | `model=qwen2.5:7b; correct=6/6; accuracy=1.000` |
| Probe: `live_multi_role_workflow` | `status=completed; artifacts=5; role_calls=5; total_s=12.16; quality=gate:passed,artifact:passed,acceptance:passed,run_evidence:passed` |
| `uv run python scripts/run_live_workflow.py --model llama3.2:3b` | `completed`; 5 live calls; 19.29s total; 5 artifacts (1067/1133/746/905/1048 chars); quality all passed; exit `0`; record `results/live-workflow.json` |
| `uv run pytest -m live evals/test_live.py -q` | **`4 passed in 40.03s`**; exit `0` |
| `bash scripts/run_live_evals.sh` | probe `4/4`; `4 passed in 45.28s`; final line `== all live model gates passed ==`; exit `0` |

Offline default suite remains deterministic: `uv run pytest -q` → `65 passed, 8 deselected in 14.57s`; gate exits `0` (`65 passed, 8 deselected in 11.89s`, probe `3/3`, scenarios `11/11`, `== all demo gates passed ==`).

## Full multi-role live execution

- `WorkflowSession(requirement, target_path=..., execution_mode="live", live_model="llama3.2:3b")` executes all five role nodes through `run_live_role_report`.
- Each role attempt creates a `PromptSnapshot` with `model` and `duration_s`, appends `LIVE_MODEL` / `LIVE_DURATION_S` to the snapshot text, and emits `live_model_report_generated`.
- Each live artifact wraps the model report with role/node/attempt context, requirement, target path, model, duration, optional feedback, loaded spec IDs, role-specific evidence fields, and a `Live model report:` section.
- Human-confirmation gates still wait for approval; decision/outcome logic, fault injection (`missing_test_evidence`), Git-authorization recording, and the deterministic default mode are unchanged.
- Probe-recorded live workflow: `completed`, 5 role calls, 12.16s total, quality all passed.
- Standalone script: `completed`, 5 live calls, 19.29s total; artifacts:

| Node | Artifact chars | First line |
|---|---:|---|
| `requirement_analysis` | 1067 | `Product Manager live model report (PM)` |
| `development` | 1133 | `Tech Expert live model report (Tech)` |
| `code_review` | 746 | `Review Expert live model report (Review)` |
| `integration_test` | 905 | `E2E Test Expert live model report (E2E)` |
| `delivery_closure` | 1048 | `Delivery Specialist live model report (Delivery)` |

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

- **qwen2.5:7b:** **6/6 correct, accuracy 1.000**; durations from the earlier labelled calibration run `[7.04, 4.07, 5.94, 2.85, 2.51, 2.87]` s (first call includes model warm-up; mean ≈ 4.21 s). Probe threshold requires `>= 5/6`; observed `6/6`.
- **Rejected as default judge:** `llama3.2:3b` was faster but scored `5/6` in an earlier calibration prototype (false negative on one valid pass answer); retained only for live role-report/live-workflow paths.
- **Live role report (`llama3.2:3b`, latest probe):** 2.42 s, 814 chars; report begins with `**Role Report**` and: “I have successfully implemented an export feature in the `src/list` module, allowing authorized users to initiate exports while denying access to unauthorized users…”. This is a real model-generated report for the article-inspired requirement, not a deterministic template.

## Resource and residency observations

`ollama ps` after an earlier probe showed:

```text
NAME          ID              SIZE      PROCESSOR          CONTEXT    UNTIL
qwen2.5:7b    845dbda0ea48    5.4 GB    31%/69% CPU/GPU    4096       4 minutes from now
```

- Observed model residency: 5.4 GB, 31%/69% CPU/GPU split, context 4096 while loaded.
- No cloud provider latency, token/cost accounting, minimum RAM/VRAM, role-specific model routing, or concurrent multi-model resource behavior was measured — **NOT VERIFIED**.

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `POC_LIVE_MODEL` | `llama3.2:3b` | Local model used for live role reports (all five roles in live workflow) |
| `POC_LIVE_JUDGE_MODEL` | `qwen2.5:7b` | Local model used for the structured binary judge |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama HTTP endpoint |

The deterministic default gate (`uv run pytest -q`, `scripts/run_evals.sh`) does not require Ollama; only marker-`live` tests and the live probe/runner/workflow import this optional layer.

## Evidence artifacts

- Probe record: `results/live-model-probe.json` (generated, gitignored; contains checks, role report text, calibration results, live workflow summary, `ollama ps` output).
- Full workflow record: `results/live-workflow.json` (generated, gitignored; contains status, artifact chars/first lines, per-role model calls/durations, quality).
- Live test file: `evals/test_live.py` (4 tests; marker `live`; excluded from default offline pytest).
- Scripts: `scripts/probe_live_model.py`, `scripts/run_live_workflow.py`, `scripts/run_live_evals.sh`, `scripts/run_promptfoo_eval.sh`; adapter: `src/codeflow_poc/live_model.py`; engine integration: `src/codeflow_poc/engine.py` (`execution_mode="live"`); optional Promptfoo suite: `evals/promptfoo/`.
- CI live-smoke job is triggered by manual `workflow_dispatch` in `.github/workflows/ci.yml`; hosted live-smoke passed in run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) for the prior revision (offline + deterministic-gate also passed). Full-live commit `d7af360` push run [`52496292016`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52496292016) passed `offline` and `deterministic-gate`; `live-smoke` was skipped on push (manual dispatch only).

## Promptfoo eval

Optional Promptfoo `0.128.0` evaluation wraps `run_live_role_report` through `evals/promptfoo/provider.py` with five role cases and shared/role assertions. Observed: config valid; `5 passed (100%)`, 25 assertions, `0 failed`/`0 errors` (eval ID `eval-e5L-2026-12-29T10:29:23`, `results/promptfoo/eval.json`); calibration with `echo` provider `1 passed` (known-good) / `4 failed` (known-bad, expected), `0 errors`. Full details: [`docs/promptfoo-eval.md`](promptfoo-eval.md).

## Limits / NOT VERIFIED

- Cloud providers (Codex/Claude/OpenAI/DeepSeek/GLM/Kimi/Qwen), provider token/cost accounting, role-specific model routing, and trajectory/component/conversational suites over real LLM traces remain out of scope / **NOT VERIFIED**.
- The live layer is an optional local adapter on top of the deterministic engine; it does not replace the deterministic gate or pretend deterministic mode calls models.
- Hosted `live-smoke` for the full multi-role live extension (commit `d7af360`) is **NOT VERIFIED**; push run 52496292016 skipped it. All live model/workflow results above are local.
- Hosted Promptfoo CI, Promptfoo result sharing, other local role-report models, and semantic `llm-rubric` grading are **NOT VERIFIED**; Promptfoo is a separately installed local CLI requiring Node >=22.22.0.
