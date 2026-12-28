"""Tests for quality coverage, metrics, and artifact diff."""

from __future__ import annotations

import pytest

from codeflow_poc.demo import (
    EXAMPLE_REQUIREMENT,
    EXAMPLE_TARGET_PATH,
    drive_happy_flow,
)
from codeflow_poc.engine import EXACT_START_CONFIRMATION, WorkflowSession
from codeflow_poc.quality import (
    artifact_diff,
    attempt_decisions,
    completed_flow,
    metrics_summary,
    quality_coverage,
)


def _session(**kwargs) -> WorkflowSession:
    return WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id="quality",
        **kwargs,
    )


def test_quality_coverage_initial_session_is_not_evaluated() -> None:
    session = _session()
    assert {item.category: item.status for item in quality_coverage(session)} == {
        "gate": "not_evaluated",
        "artifact": "not_evaluated",
        "acceptance": "not_evaluated",
        "run_evidence": "not_evaluated",
    }


def test_metrics_summary_happy_path() -> None:
    session = drive_happy_flow(_session())
    metrics = metrics_summary(session)
    assert metrics["status"] == "completed"
    assert metrics["nodes_completed"] == 6
    assert metrics["nodes_skipped"] == 0
    assert metrics["rework_attempts"] == 0
    assert metrics["artifacts"] == 5
    assert metrics["artifact_versions"] == 5
    assert metrics["prompt_snapshots"] == 5
    assert metrics["git_authorization"] == "authorize_commit"
    assert "not_measured" in metrics["token_usage"]
    assert metrics["files_not_rolled_back"] is False
    assert tuple(completed_flow(session)) == (
        "requirement_analysis",
        "development",
        "code_review",
        "integration_test",
        "git_commit_authorization",
        "delivery_closure",
    )
    assert attempt_decisions(session, "delivery_closure") == ("approve",)


def test_metrics_summary_counts_rework_after_review_rejection() -> None:
    session = _session(scripted_outcomes={"code_review": ["reject", "pass"]})
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()
    metrics = metrics_summary(session)
    assert metrics["status"] == "waiting_confirmation"
    assert metrics["attempts_by_node"]["development"] == 2
    assert metrics["attempts_by_node"]["code_review"] == 2
    assert metrics["rework_attempts"] == 2
    assert metrics["artifact_versions"] == 6
    assert attempt_decisions(session, "code_review") == ("reject", "pass")


def test_artifact_diff_reports_changed_lines_and_validates_versions() -> None:
    session = _session(scripted_outcomes={"code_review": ["reject", "pass"]})
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()
    diff = artifact_diff(session, "development", 1, 2)
    assert any("Feedback addressed" in line for line in diff)
    assert any("Attempt: 2" in line for line in diff)
    with pytest.raises(ValueError, match="Unknown artifact version"):
        artifact_diff(session, "development", 1, 99)
    with pytest.raises(KeyError, match="No artifact"):
        artifact_diff(session, "start", 1, 2)


def test_quality_coverage_after_termination_reports_gate_failed() -> None:
    session = _session()
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.terminate("stop")
    statuses = {item.category: item.status for item in quality_coverage(session)}
    assert statuses["gate"] == "failed"
    assert statuses["acceptance"] == "not_evaluated"
    assert metrics_summary(session)["files_not_rolled_back"] is True
