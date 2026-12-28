"""Quality coverage, local metrics summary, and artifact version comparison."""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from typing import Any

from .engine import NodeStatus, SessionState, WorkflowSession

PASSED = "passed"
FAILED = "failed"
MISSING_EVIDENCE = "missing_evidence"
NOT_EVALUATED = "not_evaluated"


@dataclass(frozen=True)
class QualityItem:
    category: str
    status: str
    detail: str


def _role_nodes(session: WorkflowSession) -> list[str]:
    return [node.id for node in session.workflow.nodes if node.type == "role"]


def _e2e_node_id(session: WorkflowSession) -> str | None:
    if "integration_test" in session.node_states:
        return "integration_test"
    for node in session.workflow.nodes:
        if node.role == "e2e_expert":
            return node.id
    return None


def _gate_item(session: WorkflowSession) -> QualityItem:
    required = [
        node.id
        for node in session.workflow.nodes
        if node.requires_human_confirmation and node.type in {"role", "condition"}
    ]
    statuses = {node_id: session.node_states[node_id].status for node_id in required}
    if session.state == SessionState.COMPLETED and all(
        status in {NodeStatus.COMPLETED, NodeStatus.SKIPPED} for status in statuses.values()
    ):
        return QualityItem("gate", PASSED, "all required human gates completed")
    if session.state == SessionState.TERMINATED:
        return QualityItem("gate", FAILED, "session terminated before gate coverage completed")
    return QualityItem("gate", NOT_EVALUATED, "human gate coverage is not complete yet")


def _artifact_item(session: WorkflowSession) -> QualityItem:
    role_ids = _role_nodes(session)
    completed = [
        node_id
        for node_id in role_ids
        if session.node_states[node_id].status == NodeStatus.COMPLETED
    ]
    missing = [
        node_id
        for node_id in completed
        if node_id not in session.artifacts
        or not session.artifacts[node_id].versions
        or not session.artifacts[node_id].current.content.strip()
    ]
    if missing:
        return QualityItem(
            "artifact", MISSING_EVIDENCE, f"missing artifacts for: {','.join(missing)}"
        )
    all_settled = all(
        session.node_states[node_id].status in {NodeStatus.COMPLETED, NodeStatus.SKIPPED}
        for node_id in role_ids
    )
    if session.state == SessionState.COMPLETED and all_settled:
        return QualityItem("artifact", PASSED, "all completed role artifacts are present")
    return QualityItem("artifact", NOT_EVALUATED, "role artifacts are still in progress")


def _acceptance_item(session: WorkflowSession) -> QualityItem:
    node_id = _e2e_node_id(session)
    if node_id is None:
        return QualityItem("acceptance", NOT_EVALUATED, "no integration-test node in workflow")
    state = session.node_states[node_id]
    if state.status == NodeStatus.SKIPPED:
        return QualityItem("acceptance", NOT_EVALUATED, "integration-test node was skipped")
    if state.status == NodeStatus.PENDING:
        return QualityItem("acceptance", NOT_EVALUATED, "integration-test node not reached")
    artifact = session.artifacts.get(node_id)
    if artifact is None or not artifact.versions:
        return QualityItem("acceptance", MISSING_EVIDENCE, "no integration-test artifact version")
    version = artifact.current
    if not version.evidence_complete:
        return QualityItem("acceptance", MISSING_EVIDENCE, "integration-test evidence is incomplete")
    content = version.content
    if "Acceptance criteria: PASS" in content:
        return QualityItem("acceptance", PASSED, "acceptance criteria pass with recorded evidence")
    if "Acceptance criteria: FAIL" in content:
        return QualityItem("acceptance", FAILED, "acceptance criteria failed")
    return QualityItem("acceptance", MISSING_EVIDENCE, "acceptance criteria evidence is absent")


def _run_evidence_item(session: WorkflowSession) -> QualityItem:
    role_ids = _role_nodes(session)
    missing_prompts: list[str] = []
    incomplete_artifacts: list[str] = []
    for node_id in role_ids:
        state = session.node_states[node_id]
        if state.status != NodeStatus.COMPLETED:
            continue
        attempt = state.last_attempt
        if attempt is None or attempt.prompt_snapshot is None:
            missing_prompts.append(node_id)
        artifact = session.artifacts.get(node_id)
        if artifact is None or not artifact.versions or not artifact.current.evidence_complete:
            incomplete_artifacts.append(node_id)
    if missing_prompts:
        return QualityItem(
            "run_evidence",
            MISSING_EVIDENCE,
            f"missing prompt snapshots for: {','.join(missing_prompts)}",
        )
    if incomplete_artifacts:
        return QualityItem(
            "run_evidence",
            MISSING_EVIDENCE,
            f"incomplete run evidence for: {','.join(incomplete_artifacts)}",
        )
    all_settled = all(
        session.node_states[node_id].status in {NodeStatus.COMPLETED, NodeStatus.SKIPPED}
        for node_id in role_ids
    )
    if session.state == SessionState.COMPLETED and all_settled and session.events:
        return QualityItem("run_evidence", PASSED, "event timeline and prompt snapshots present")
    return QualityItem("run_evidence", NOT_EVALUATED, "run evidence is still in progress")


def quality_coverage(session: WorkflowSession) -> list[QualityItem]:
    return [
        _gate_item(session),
        _artifact_item(session),
        _acceptance_item(session),
        _run_evidence_item(session),
    ]


def format_quality_coverage(session: WorkflowSession) -> str:
    return ",".join(f"{item.category}:{item.status}" for item in quality_coverage(session))


def completed_flow(session: WorkflowSession) -> tuple[str, ...]:
    return tuple(
        node.id
        for node in session.workflow.nodes
        if node.type in {"role", "condition"}
        and session.node_states[node.id].status
        in {NodeStatus.COMPLETED, NodeStatus.SKIPPED}
    )


def attempt_decisions(session: WorkflowSession, node_id: str) -> tuple[str, ...]:
    state = session.node_states[node_id]
    return tuple(
        attempt.decision
        for attempt in state.attempts
        if attempt.decision is not None
    )


def metrics_summary(session: WorkflowSession) -> dict[str, Any]:
    attempts_by_node = {
        node_id: state.attempt_count
        for node_id, state in session.node_states.items()
        if state.attempt_count
    }
    return {
        "status": session.state.value,
        "nodes_completed": sum(
            1 for state in session.node_states.values() if state.status == NodeStatus.COMPLETED
        ),
        "nodes_skipped": sum(
            1 for state in session.node_states.values() if state.status == NodeStatus.SKIPPED
        ),
        "attempts_by_node": attempts_by_node,
        "rework_attempts": sum(
            max(0, state.attempt_count - 1) for state in session.node_states.values()
        ),
        "artifacts": len(session.artifacts),
        "artifact_versions": sum(len(artifact.versions) for artifact in session.artifacts.values()),
        "prompt_snapshots": len(session.prompt_snapshots),
        "events": len(session.events),
        "git_authorization": session.git_authorization or "not_reached",
        "token_usage": "not_measured (deterministic simulator; no model calls)",
        "files_not_rolled_back": session.files_not_rolled_back,
        "termination_note": session.termination_note,
    }


def artifact_diff(
    session: WorkflowSession, node_id: str, version_a: int, version_b: int
) -> list[str]:
    artifact = session.artifacts.get(node_id)
    if artifact is None:
        raise KeyError(f"No artifact for node {node_id!r}")
    by_version = {version.version: version for version in artifact.versions}
    if version_a not in by_version or version_b not in by_version:
        raise ValueError(f"Unknown artifact version: {version_a!r} or {version_b!r}")
    before = by_version[version_a].content.splitlines()
    after = by_version[version_b].content.splitlines()
    return list(
        difflib.unified_diff(
            before,
            after,
            fromfile=f"{node_id}@v{version_a}",
            tofile=f"{node_id}@v{version_b}",
            lineterm="",
        )
    )
