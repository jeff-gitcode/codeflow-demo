"""Tests for the specification library."""

from __future__ import annotations

import pytest

from codeflow_poc.specs import SpecLibrary, scope_matches


def test_default_catalog_counts_and_empty_specs_not_loaded() -> None:
    library = SpecLibrary()
    assert library.category_counts() == {"constraints": 8, "architecture": 3, "product": 0}
    assert library.active_specs() == []
    assert library.active_specs_for("src/list") == []
    assert library.pending_changes() == []


def test_propose_accept_change_versions_and_history() -> None:
    library = SpecLibrary()
    change = library.propose_change(
        "coding_standard",
        "Use explicit permission checks.",
        scope=("src/list",),
        source="AI draft",
        proposed_by="ai",
    )
    doc = library.doc("coding_standard")
    assert change.status == "pending_review"
    assert doc.status == "pending_evidence"
    assert doc.version == 0
    assert library.pending_changes() == [change]
    accepted = library.accept_change(change.id, reviewer="human-reviewer", note="ok")
    assert accepted.is_active is True
    assert accepted.version == 1
    assert accepted.scope == ["src/list"]
    assert accepted.history[-1]["reviewer"] == "human-reviewer"
    assert change.status == "accepted"
    assert library.pending_changes() == []


def test_accept_requires_human_reviewer() -> None:
    library = SpecLibrary()
    change = library.propose_change("coding_standard", "Content")
    with pytest.raises(ValueError, match="human reviewer"):
        library.accept_change(change.id, reviewer="  ")
    with pytest.raises(ValueError, match="human reviewer"):
        library.reject_change(change.id, reviewer="")


def test_reject_change_leaves_active_unchanged() -> None:
    library = SpecLibrary()
    change = library.propose_change("coding_standard", "First content")
    library.accept_change(change.id, reviewer="human")
    second = library.propose_change("coding_standard", "Second content")
    doc = library.doc("coding_standard")
    assert doc.version == 1
    library.reject_change(second.id, reviewer="human", note="not yet")
    assert doc.version == 1
    assert doc.content == "First content"
    assert second.status == "rejected"


def test_scope_matching_and_active_specs_for() -> None:
    assert scope_matches("*", "src/list/export.py")
    assert scope_matches("**", "anything")
    assert scope_matches("src/list", "src/list/export.py")
    assert scope_matches("src/list", "src/list")
    assert scope_matches("src/*", "src/list/export.py")
    assert not scope_matches("src/list", "docs/guide.md")
    library = SpecLibrary()
    change = library.propose_change(
        "coding_standard", "Rule for list", scope=("src/list",)
    )
    library.accept_change(change.id, reviewer="human")
    assert [doc.id for doc in library.active_specs_for("src/list/export.py")] == [
        "coding_standard"
    ]
    assert library.active_specs_for("docs/guide.md") == []


def test_product_document_preserves_original_and_blocks_ai_rewrite() -> None:
    library = SpecLibrary()
    original = "Original product source text."
    doc = library.import_product_document(
        "product_prd", "Product PRD", original, scope=("src/list",)
    )
    assert doc.is_active is True
    assert doc.content == original
    with pytest.raises(PermissionError, match="preserve original"):
        library.propose_change("product_prd", "AI rewrite", proposed_by="ai")
    assert doc.content == original
    with pytest.raises(ValueError, match="already exists"):
        library.import_product_document("product_prd", "Again", "text")


def test_unknown_document_and_empty_content_errors() -> None:
    library = SpecLibrary()
    with pytest.raises(KeyError, match="Unknown specification"):
        library.doc("missing_doc")
    with pytest.raises(ValueError, match="must not be empty"):
        library.propose_change("coding_standard", "   ")
    library.propose_change("coding_standard", "ok")
    change_id = library.pending_changes()[0].id
    library.accept_change(change_id, reviewer="human")
    with pytest.raises(ValueError, match="not pending"):
        library.accept_change(change_id, reviewer="human")
