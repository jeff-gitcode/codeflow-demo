"""Tests for the deterministic workflow session engine."""

from __future__ import annotations

import pytest

from codeflow_poc.demo import (
    EXAMPLE_REQUIREMENT,
    EXAMPLE_TARGET_PATH,
    drive_happy_flow,
)
from codeflow_poc.engine import (
    EXACT_START_CONFIRMATION,
    GateError,
    NodeStatus,
    SessionState,
    WorkflowSession,
)
from codeflow_poc.quality import format_quality_coverage, quality_coverage


def _session(session_id: str = "test", **kwargs) -> WorkflowSession:
    return WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id=session_id,
        **kwargs,
    )


def _start(session: WorkflowSession, *, skip_nodes: tuple[str, ...] = ()) -> None:
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION, skip_nodes=skip_nodes)


def _finish_after_integration(session: WorkflowSession, authorization: str = "authorize_commit") -> None:
    session.approve_current()
    session.resolve_git_authorization(authorization)
    session.approve_current()


def test_initial_session_requires_clarifications_and_confirmation() -> None:
    session = _session()
    assert session.state == SessionState.CLARIFYING
    assert len(session.clarification_cards) == 5
    assert not session.clarifications_resolved
    assert session.start_confirmed is False
    assert session.requirement_card.recommended_plan
    assert session.node_states["requirement_analysis"].status == NodeStatus.PENDING


def test_confirm_start_requires_resolved_clarifications() -> None:
    session = _session()
    with pytest.raises(GateError, match="clarification"):
        session.confirm_start(EXACT_START_CONFIRMATION)
    assert session.start_confirmed is False


def test_confirm_start_requires_exact_phrase() -> None:
    session = _session()
    session.accept_recommended_clarifications()
    assert session.state == SessionState.READY
    with pytest.raises(GateError, match="Explicit confirmation"):
        session.confirm_start("start now")
    assert session.start_confirmed is False
    session.confirm_start(EXACT_START_CONFIRMATION)
    assert session.start_confirmed is True
    assert session.state == SessionState.WAITING_CONFIRMATION
    assert session.current_node_id == "requirement_analysis"


def test_approve_current_requires_waiting_role_node() -> None:
    session = _session()
    with pytest.raises(GateError, match="No node is waiting"):
        session.approve_current()
    _start(session)
    session.approve_current()  # requirement analysis -> integration test waiting
    session.approve_current()  # integration test -> git condition waiting
    with pytest.raises(GateError, match="not a human-confirmed role node"):
        session.approve_current()


def test_confirm_start_rejects_invalid_skip_nodes() -> None:
    session = _session()
    session.accept_recommended_clarifications()
    with pytest.raises(GateError, match="cannot be skipped"):
        session.confirm_start(EXACT_START_CONFIRMATION, skip_nodes=("start",))
    assert session.start_confirmed is False
    assert session.state == SessionState.READY


def test_happy_path_completes_with_evidence() -> None:
    session = drive_happy_flow(_session("happy"))
    assert session.state == SessionState.COMPLETED
    assert session.current_node_id is None
    assert session.git_authorization == "authorize_commit"
    assert len(session.artifacts) == 5
    assert len(session.prompt_snapshots) == 5
    assert session.events
    for node_id in (
        "requirement_analysis",
        "development",
        "code_review",
        "integration_test",
        "git_commit_authorization",
        "delivery_closure",
    ):
        assert session.node_states[node_id].status == NodeStatus.COMPLETED
    assert "acceptance:passed" in format_quality_coverage(session)
    assert all(item.status == "passed" for item in quality_coverage(session))


def test_reject_current_reruns_node_and_versions_artifact() -> None:
    session = _session()
    _start(session)
    assert session.current_node_id == "requirement_analysis"
    session.reject_current("Clarify acceptance criteria")
    assert session.state == SessionState.WAITING_CONFIRMATION
    state = session.node_states["requirement_analysis"]
    assert state.attempt_count == 2
    assert state.attempts[0].status == NodeStatus.FAILED
    assert state.attempts[0].decision == "reject"
    artifact = session.artifacts["requirement_analysis"]
    assert len(artifact.versions) == 2
    assert "Clarify acceptance criteria" in artifact.current.content
    session.approve_current()
    _finish_after_integration(session)
    assert session.state == SessionState.COMPLETED


def test_reject_current_requires_feedback() -> None:
    session = _session()
    _start(session)
    with pytest.raises(GateError, match="Feedback is required"):
        session.reject_current("   ")


def test_review_rejection_returns_to_development_and_preserves_attempts() -> None:
    session = _session(scripted_outcomes={"code_review": ["reject", "pass"]})
    _start(session)
    session.approve_current()  # requirement analysis -> dev/review/rework/review -> integration wait
    assert session.node_states["development"].attempt_count == 2
    assert session.node_states["code_review"].attempt_count == 2
    decisions = [a.decision for a in session.node_states["code_review"].attempts]
    assert decisions == ["reject", "pass"]
    assert "Feedback addressed" in session.artifacts["development"].current.content
    _finish_after_integration(session)
    assert session.state == SessionState.COMPLETED


def test_return_upstream_validates_target_and_tracks_attempts() -> None:
    session = _session()
    _start(session)
    session.approve_current()  # integration test waiting
    with pytest.raises(GateError, match="cannot return"):
        session.return_upstream("delivery_closure", "wrong target")
    session.return_upstream("development", "Test evidence shows permission mismatch")
    assert session.node_states["development"].attempt_count == 2
    assert session.node_states["integration_test"].attempt_count == 2
    assert session.node_states["integration_test"].attempts[0].decision == "return_upstream"
    _finish_after_integration(session)
    assert session.state == SessionState.COMPLETED
    assert [a.decision for a in session.node_states["integration_test"].attempts] == [
        "return_upstream",
        "approve",
    ]


def test_git_authorization_choices_and_validation() -> None:
    session = _session()
    _start(session)
    session.approve_current()  # requirement analysis -> integration waiting
    session.approve_current()  # integration -> git condition waiting
    assert session.current_node_id == "git_commit_authorization"
    with pytest.raises(GateError, match="not allowed"):
        session.resolve_git_authorization("skip_commit")
    session.resolve_git_authorization("verify_only")
    assert session.git_authorization == "verify_only"
    assert session.current_node_id == "delivery_closure"
    session.approve_current()
    assert session.state == SessionState.COMPLETED
    assert "Git authorization: verify_only" in session.artifacts["delivery_closure"].current.content


def test_terminate_marks_current_node_failed_and_preserves_artifacts() -> None:
    session = _session()
    _start(session)
    artifacts_before = len(session.artifacts)
    assert artifacts_before == 1
    session.terminate("POC stop requested")
    assert session.state == SessionState.TERMINATED
    assert session.current_node_id == "requirement_analysis"
    assert session.node_states["requirement_analysis"].status == NodeStatus.FAILED
    assert session.node_states["requirement_analysis"].attempts[-1].decision == "terminated"
    assert session.files_not_rolled_back is True
    assert len(session.artifacts) == artifacts_before
    with pytest.raises(GateError, match="already terminated"):
        session.terminate("again")


def test_skip_node_marks_skipped_and_completes() -> None:
    session = _session()
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION, skip_nodes=("code_review",))
    assert session.current_node_id == "requirement_analysis"
    session.approve_current()  # requirement analysis -> development -> skipped review -> integration wait
    assert session.node_states["code_review"].status == NodeStatus.SKIPPED
    assert session.current_node_id == "integration_test"
    _finish_after_integration(session)
    assert session.state == SessionState.COMPLETED
    assert all(item.status == "passed" for item in quality_coverage(session))


def test_fault_missing_test_evidence_marks_quality_missing() -> None:
    session = drive_happy_flow(_session(fault="missing_test_evidence"))
    assert session.state == SessionState.COMPLETED
    statuses = {item.category: item.status for item in quality_coverage(session)}
    assert statuses["gate"] == "passed"
    assert statuses["artifact"] == "passed"
    assert statuses["acceptance"] == "missing_evidence"
    assert statuses["run_evidence"] == "missing_evidence"


def test_unknown_fault_raises() -> None:
    with pytest.raises(ValueError, match="Unknown fault"):
        _session(fault="not-a-fault")


def test_unsupported_demo_mode_rejected(monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MODE", "live")
    with pytest.raises(ValueError, match="Unsupported DEMO_MODE"):
        _session()
