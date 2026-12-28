# Framework Notes — CodeFlow Workflow POC

- **Source article retrieval:** direct desktop request returned a source host verification page (`verification page`); a mobile user-agent request returned the full article HTML and the `js_content` body. Recorded in `docs/input-requirements.md`.
- **Python runtime:** standard library only (`dataclasses`, `enum`, `json`, `fnmatch`, `difflib`, `argparse`, `pathlib`). Verified on Python 3.14.4 with pytest 9.2.0 under uv 0.11.7.
- **Build backend:** `uv_build` from the uv project template; `uv sync` built/installed `codeflow-poc 0.1.0`.
- **Deterministic behavior:** no wall-clock comparisons, random IDs in assertions, model calls, or network calls in the POC target.
- **Scope-match behavior:** path matching uses `*`/`**`, exact/directory prefix, and `fnmatch` glob checks; locked by `tests/test_specs.py::test_scope_matching_and_active_specs_for`.
- **Simulation boundary:** role reports, prompt snapshots, artifacts, and quality checks are deterministic engine outputs; they are explicitly labeled `deterministic-simulator` and token usage is reported as `not_measured`.
