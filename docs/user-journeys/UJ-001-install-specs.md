# UJ-001 — Install dependencies and inspect the default specification catalog

- **Requirement:** FR-09 (specification catalog); setup prerequisites
- **Actor:** Developer / operator
- **Surface:** CLI (`uv sync`, `uv run python -m codeflow_poc specs`)
- **Preconditions:** Python 3.12+ and uv available in the repository root.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-001-install-specs.md`](../acceptance-criteria/UJ-001-install-specs.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Run `uv sync`. | Exit `0`; environment resolves package and pytest from `uv.lock`. |
| 2 | Run `uv run python -m codeflow_poc specs`. | Exit `0`; JSON shows `constraints=8`, `architecture=3`, `product=0`, `active=[]`, and 11 pending/empty spec ids. |
| 3 | Review `docs/evidence.md` / CLI output. | No default spec is active or loaded before a human-approved change. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-001-install-specs.md`](../acceptance-criteria/UJ-001-install-specs.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_cli.py::test_cli_specs` | CLI specs output/counts |
| `tests/test_specs.py::test_default_catalog_counts_and_empty_specs_not_loaded` | Catalog counts, empty specs not loaded |
| `tests/test_config.py::test_default_settings` | Config defaults |

## Evidence

`docs/evidence.md` CLI specs row; `docs/gate-report.md`; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
