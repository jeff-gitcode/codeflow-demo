"""Specification knowledge base with human-approved changes and scope matching."""

from __future__ import annotations

import fnmatch
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .config import get_settings


@dataclass
class SpecDocument:
    id: str
    title: str
    category: str
    content: str = ""
    version: int = 0
    status: str = "pending_evidence"
    scope: list[str] = field(default_factory=lambda: ["*"])
    history: list[dict[str, Any]] = field(default_factory=list)

    @property
    def is_active(self) -> bool:
        return self.status == "active" and bool(self.content.strip())


@dataclass
class SpecChangeSuggestion:
    id: str
    doc_id: str
    proposed_content: str
    proposed_scope: tuple[str, ...]
    source: str
    proposed_by: str
    status: str = "pending_review"
    reviewer: str | None = None
    review_note: str = ""


def _normalize_path(value: str) -> str:
    return value.replace("\\", "/").strip("/")


def scope_matches(pattern: str, target_path: str) -> bool:
    if pattern in {"*", "**", ""}:
        return True
    normalized = _normalize_path(target_path or "")
    rule = _normalize_path(pattern)
    if normalized == rule or normalized.startswith(rule + "/"):
        return True
    if any(ch in rule for ch in "*?["):
        return fnmatch.fnmatch(normalized, rule)
    return False


class SpecLibrary:
    def __init__(self, catalog_path: str | Path | None = None) -> None:
        path = (
            Path(catalog_path)
            if catalog_path is not None
            else get_settings().data_dir / "spec_catalog.json"
        )
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self._docs: dict[str, SpecDocument] = {}
        for item in raw:
            doc = SpecDocument(
                id=str(item["id"]),
                title=str(item["title"]),
                category=str(item["category"]),
            )
            self._docs[doc.id] = doc
        self._changes: dict[str, SpecChangeSuggestion] = {}
        self._change_counter = 0

    def documents(self) -> list[SpecDocument]:
        return list(self._docs.values())

    def doc(self, doc_id: str) -> SpecDocument:
        try:
            return self._docs[doc_id]
        except KeyError as exc:
            raise KeyError(f"Unknown specification document: {doc_id}") from exc

    def active_specs(self) -> list[SpecDocument]:
        return [doc for doc in self._docs.values() if doc.is_active]

    def active_specs_for(self, target_path: str) -> list[SpecDocument]:
        matched: list[SpecDocument] = []
        for doc in self._docs.values():
            if not doc.is_active:
                continue
            if any(scope_matches(pattern, target_path) for pattern in doc.scope):
                matched.append(doc)
        return matched

    def pending_changes(self) -> list[SpecChangeSuggestion]:
        return [change for change in self._changes.values() if change.status == "pending_review"]

    def changes_for(self, doc_id: str) -> list[SpecChangeSuggestion]:
        return [change for change in self._changes.values() if change.doc_id == doc_id]

    def change(self, change_id: str) -> SpecChangeSuggestion:
        try:
            return self._changes[change_id]
        except KeyError as exc:
            raise KeyError(f"Unknown specification change: {change_id}") from exc

    def propose_change(
        self,
        doc_id: str,
        content: str,
        *,
        scope: Iterable[str] | None = None,
        source: str = "AI draft",
        proposed_by: str = "ai",
    ) -> SpecChangeSuggestion:
        doc = self.doc(doc_id)
        if not content.strip():
            raise ValueError("Proposed specification content must not be empty")
        if doc.category == "product" and proposed_by != "human":
            raise PermissionError(
                "Product documents preserve original content; AI rewrites are not allowed"
            )
        self._change_counter += 1
        change_id = f"chg-{self._change_counter:03d}"
        normalized_scope = tuple(scope) if scope is not None else tuple(doc.scope)
        change = SpecChangeSuggestion(
            id=change_id,
            doc_id=doc_id,
            proposed_content=content.strip(),
            proposed_scope=normalized_scope or ("*",),
            source=source,
            proposed_by=proposed_by,
        )
        self._changes[change_id] = change
        return change

    def accept_change(
        self, change_id: str, *, reviewer: str, note: str = ""
    ) -> SpecDocument:
        if not reviewer.strip():
            raise ValueError("A human reviewer is required to accept a specification change")
        change = self.change(change_id)
        if change.status != "pending_review":
            raise ValueError(f"Change {change_id} is not pending review")
        doc = self.doc(change.doc_id)
        new_version = doc.version + 1
        doc.content = change.proposed_content
        doc.scope = list(change.proposed_scope)
        doc.version = new_version
        doc.status = "active"
        doc.history.append(
            {
                "version": new_version,
                "change_id": change.id,
                "source": change.source,
                "proposed_by": change.proposed_by,
                "reviewer": reviewer.strip(),
                "note": note.strip(),
            }
        )
        change.status = "accepted"
        change.reviewer = reviewer.strip()
        change.review_note = note.strip()
        return doc

    def reject_change(
        self, change_id: str, *, reviewer: str, note: str = ""
    ) -> SpecChangeSuggestion:
        if not reviewer.strip():
            raise ValueError("A human reviewer is required to reject a specification change")
        change = self.change(change_id)
        if change.status != "pending_review":
            raise ValueError(f"Change {change_id} is not pending review")
        change.status = "rejected"
        change.reviewer = reviewer.strip()
        change.review_note = note.strip()
        return change

    def import_product_document(
        self,
        doc_id: str,
        title: str,
        original_text: str,
        *,
        scope: Iterable[str] | None = None,
    ) -> SpecDocument:
        if not doc_id.strip() or not title.strip() or not original_text.strip():
            raise ValueError("Product document id, title, and original text are required")
        if doc_id in self._docs:
            raise ValueError(f"Specification document already exists: {doc_id}")
        doc = SpecDocument(
            id=doc_id,
            title=title.strip(),
            category="product",
            content=original_text,
            version=1,
            status="active",
            scope=list(scope) if scope is not None else ["*"],
            history=[
                {
                    "version": 1,
                    "source": "human original import",
                    "proposed_by": "human",
                    "reviewer": "human",
                    "note": "Original product document imported unchanged",
                }
            ],
        )
        self._docs[doc_id] = doc
        return doc

    def category_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {"constraints": 0, "architecture": 0, "product": 0}
        for doc in self._docs.values():
            counts[doc.category] = counts.get(doc.category, 0) + 1
        return counts
