# 07 — Hands-on Labs

1. **Run the gate**: `RESULTS_DIR=results/final bash scripts/run_evals.sh` → observe final line `== all demo gates passed ==`.
2. **Add a clarification card**: edit `src/codeflow_poc/clarifications.py::_TEMPLATES`, then update scenario `S2` card count (currently 5) and run `uv run pytest -q`.
3. **Try a rework path via API**: create a session, answer recommended clarifications, `confirm_start(EXACT_START_CONFIRMATION)`, call `reject_current("tighten acceptance criteria")`, then inspect `session.artifacts["requirement_analysis"].versions`.
4. **Propose and accept a spec**: use `SpecLibrary().propose_change("security_standard", "Validate export permissions server-side.", scope=("src/list",))`; observe pending state; accept with `reviewer="human-reviewer"`.
5. **Inspect regression data**: after `scripts/prepare_regression_demo.py`, open `results/regression-demo/baseline.json` and `faulted.json` and compare S1 `passed`/`score` values.
6. **Add a fault**: extend `src/codeflow_poc/faults.py::FAULTS`, apply it in engine/quality code, add a negative control, and verify faulted compare exit `1`/reverted exit `0`.
