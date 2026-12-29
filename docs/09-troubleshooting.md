# 09 — Troubleshooting

| Symptom | Cause | Resolution |
|---|---|---|
| `uv: command not found` | uv not on PATH | Install uv or run with full path; verified environment has `uv 0.11.7` |
| `Failed to hardlink files` warning from uv | Cache and `.venv` on different filesystems | Harmless; set `UV_LINK_MODE=copy` if desired |
| `GateError: All clarification cards must be resolved` | Called `confirm_start` before answering cards | Use `accept_recommended_clarifications()` or `answer_clarification(...)` for all cards |
| `GateError: Explicit confirmation phrase ... is required` | Wrong start phrase | Send exactly `确认启动 Super Agent` |
| `GateError: No node is waiting for confirmation` | Tried to approve when session is not waiting | Inspect `session.state`/`session.current_node_id` |
| `GateError: Node ... cannot be skipped` | Tried skipping start/condition/end | Only role nodes with `next_on_pass` can be skipped |
| `PermissionError: Product documents preserve original content` | Attempted AI rewrite of a product doc | Keep product original text; import via `import_product_document` |
| `missing_evidence` in quality output | Fault `missing_test_evidence` or absent evidence | Run without fault or inspect acceptance/run-evidence details |
| Hosted CI not running after first push | Workflow registration lag; manual dispatch needed | Push a workflow change/register workflow, run `workflow_dispatch`, and record run URL; run 52445057269 passed |
| Article URL shows verification page | Source-host anti-bot page | Record the access issue; mobile user-agent fetch worked during Step 0 |

## Live model layer (Phase 7+)

- `Ollama request failed` / connection refused: start local Ollama (`ollama serve`) and verify `curl http://127.0.0.1:11434/api/tags`.
- Missing model: pull `llama3.2:3b` and `qwen2.5:7b`, or set `POC_LIVE_MODEL` / `POC_LIVE_JUDGE_MODEL` to installed models.
- Full multi-role live execution: run `uv run python scripts/run_live_workflow.py --model llama3.2:3b`; it requires the same local Ollama models. Cloud providers/provider token accounting are out of scope / NOT VERIFIED; keep the deterministic gate green if Ollama is unavailable.
- Promptfoo eval fails to start: verify Node >=22.22.0 and a working Promptfoo CLI (`promptfoo --version`); set `PROMPTFOO_BIN` to the verified executable, run `validate config -c evals/promptfoo/promptfooconfig.yaml`, and keep `--no-share`. Hosted Promptfoo CI is **NOT VERIFIED**.
