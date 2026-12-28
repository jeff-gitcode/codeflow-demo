"""Deterministic happy-path driver for the article-inspired example."""

from __future__ import annotations

from .engine import EXACT_START_CONFIRMATION, WorkflowSession

EXAMPLE_REQUIREMENT = (
    "Add an export feature to the existing list with permission checks: "
    "users without permission cannot initiate export."
)
EXAMPLE_TARGET_PATH = "src/list"


def drive_happy_flow(
    session: WorkflowSession, *, authorization: str = "authorize_commit"
) -> WorkflowSession:
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()  # requirement analysis
    session.approve_current()  # integration test (development/review run first)
    session.resolve_git_authorization(authorization)
    session.approve_current()  # local delivery closure
    return session


def run_example(*, session_id: str = "demo-001", fault: str | None = None) -> WorkflowSession:
    session = WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id=session_id,
        fault=fault,
    )
    return drive_happy_flow(session)
