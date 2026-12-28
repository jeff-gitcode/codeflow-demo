# UJ-006 — Propose, review, and approve specifications while protecting product originals

- **Requirement:** FR-09, FR-10
- **Actor:** Requester and named human reviewer
- **Surface:** Python API (`SpecLibrary`) and scenarios S6/S7
- **Preconditions:** Default `SpecLibrary` loaded with 8 constraint + 3 architecture documents pending/empty.
- **Acceptance criteria:** [`docs/acceptance-criteria/UJ-006-spec-approval.md`](../acceptance-criteria/UJ-006-spec-approval.md)

## Journey steps

| Step | Action / command | Expected result |
|---|---|---|
| 1 | Call `propose_change` for `coding_standard` with scope `src/list`. | Change is `pending_review`; document remains pending/empty and inactive. |
| 2 | Try `accept_change` without a reviewer. | Raises `ValueError`; active document is unchanged. |
| 3 | Accept with reviewer `human-reviewer`. | Document becomes active at version 1; history records reviewer; `active_specs_for("src/list/export.py")` loads it while `docs/guide.md` excludes it. |
| 4 | Propose a second change and reject it. | Active content/version remain unchanged; suggestion is rejected. |
| 5 | Import a product document and attempt an AI rewrite. | Product text is active and unchanged; AI rewrite raises `PermissionError`. |

## Acceptance criteria

See [`docs/acceptance-criteria/UJ-006-spec-approval.md`](../acceptance-criteria/UJ-006-spec-approval.md).

## Test mapping

| Test / entry point | Coverage |
|---|---|
| `tests/test_specs.py::test_default_catalog_counts_and_empty_specs_not_loaded` | Default counts/empty specs |
| `tests/test_specs.py::test_propose_accept_change_versions_and_history` | Proposal/acceptance/version history |
| `tests/test_specs.py::test_accept_requires_human_reviewer` | Reviewer requirement |
| `tests/test_specs.py::test_reject_change_leaves_active_unchanged` | Rejection leaves active unchanged |
| `tests/test_specs.py::test_scope_matching_and_active_specs_for` | Scope filtering |
| `tests/test_specs.py::test_product_document_preserves_original_and_blocks_ai_rewrite` | Product protection |
| `tests/test_specs.py::test_unknown_document_and_empty_content_errors` | Error paths |
| `evals/test_e2e.py::test_scenario_passes[S6]` | Scenario S6 |
| `evals/test_e2e.py::test_scenario_passes[S7]` | Scenario S7 |

## Evidence

`docs/evidence.md`; scenario suite export; `docs/test-matrix/traceability.md`.

See also [`docs/test-matrix/traceability.md`](../test-matrix/traceability.md).
