"""Generic run/output shapes shared by adapters and evidence code."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TargetOutput:
    answer: str
    tools_called: tuple[str, ...] = ()
    retrieval_context: tuple[str, ...] | None = None
    context: tuple[str, ...] | None = None
    plan: tuple[str, ...] | None = None
    run_id: str | None = None
