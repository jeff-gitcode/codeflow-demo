"""Scenario adapter that exercises the real deterministic CodeFlow engine."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from codeflow_poc.demo import (  # noqa: E402
    EXAMPLE_REQUIREMENT,
    EXAMPLE_TARGET_PATH,
    drive_happy_flow,
)
from codeflow_poc.engine import (  # noqa: E402
    EXACT_START_CONFIRMATION,
    GateError,
    NodeStatus,
    WorkflowSession,
)
from codeflow_poc.quality import (  # noqa: E402
    artifact_diff,
    attempt_decisions,
    format_quality_coverage,
    metrics_summary,
)
from codeflow_poc.specs import SpecLibrary  # noqa: E402
from codeflow_poc.workflows import (  # noqa: E402
    WorkflowRegistry,
    load_builtin_workflow,
)
from evals.scenarios import Scenario  # noqa: E402


@dataclass(frozen=True)
class EvaluationCase:
    input: str
    actual_output: str
    expected_output: str
    tools_called: tuple[str, ...] = ()
    expected_tools: tuple[str, ...] = ()
    context: tuple[str, ...] | None = None
    retrieval_context: tuple[str, ...] | None = None


def _new_session(scenario_id: str, **kwargs) -> WorkflowSession:
    return WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id=scenario_id,
        **kwargs,
    )


def _finish_after_integration_wait(
    session: WorkflowSession, *, authorization: str = "authorize_commit"
) -> None:
    session.approve_current()
    session.resolve_git_authorization(authorization)
    session.approve_current()


def _s1_impl(fault: str | None) -> str:
    from codeflow_poc.quality import completed_flow

    session = _new_session("S1", fault=fault)
    drive_happy_flow(session)
    metrics = metrics_summary(session)
    return (
        f"status={session.state.value}; flow={','.join(completed_flow(session))}; "
        f"artifacts={len(session.artifacts)}; prompt_snapshots={len(session.prompt_snapshots)}; "
        f"quality={format_quality_coverage(session)}; authorization={session.git_authorization}; "
        f"rework={metrics['rework_attempts']}"
    )


def _s2(_: str | None) -> str:
    session = _new_session("S2")
    cards = len(session.clarification_cards)
    unresolved_before = sum(1 for card in session.clarification_cards if not card.is_resolved())
    blocked_unresolved = False
    try:
        session.confirm_start(EXACT_START_CONFIRMATION)
    except GateError:
        blocked_unresolved = True
    session.accept_recommended_clarifications()
    blocked_phrase = False
    try:
        session.confirm_start("start now")
    except GateError:
        blocked_phrase = True
    session.confirm_start(EXACT_START_CONFIRMATION)
    assert session.current_node_id is not None
    first_node = (
        f"{session.current_node_id}:"
        f"{session.node_states[session.current_node_id].status.value}"
    )
    return (
        f"cards={cards}; unresolved_before={unresolved_before}; "
        f"requirement_card_plan={bool(session.requirement_card.recommended_plan)}; "
        f"unresolved_blocked={blocked_unresolved}; wrong_phrase_blocked={blocked_phrase}; "
        f"started_after_confirm={session.start_confirmed}; first_node={first_node}"
    )


def _s3(_: str | None) -> str:
    session = _new_session("S3", scripted_outcomes={"code_review": ["reject", "pass"]})
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()  # requirement analysis -> dev/review/dev/review -> integration wait
    _finish_after_integration_wait(session)
    return (
        f"status={session.state.value}; "
        f"development_attempts={session.node_states['development'].attempt_count}; "
        f"code_review_attempts={session.node_states['code_review'].attempt_count}; "
        f"code_review_decisions={','.join(attempt_decisions(session, 'code_review'))}"
    )


def _s4(_: str | None) -> str:
    session = _new_session("S4")
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()  # requirement analysis -> integration test waiting
    session.return_upstream("development", "Test evidence shows permission mismatch")
    _finish_after_integration_wait(session)
    return (
        f"status={session.state.value}; "
        f"development_attempts={session.node_states['development'].attempt_count}; "
        f"code_review_attempts={session.node_states['code_review'].attempt_count}; "
        f"integration_test_attempts={session.node_states['integration_test'].attempt_count}; "
        f"integration_test_decisions={','.join(attempt_decisions(session, 'integration_test'))}"
    )


def _s5(_: str | None) -> str:
    session = _new_session("S5")
    drive_happy_flow(session, authorization="verify_only")
    delivery = session.artifacts["delivery_closure"].current.content
    return (
        f"status={session.state.value}; authorization={session.git_authorization}; "
        f"delivery_contains_verify_only={'Git authorization: verify_only' in delivery}; "
        f"quality={format_quality_coverage(session)}"
    )


def _s6(_: str | None) -> str:
    library = SpecLibrary()
    initial_active = len(library.active_specs())
    change = library.propose_change(
        "coding_standard",
        "Use explicit permission checks before export operations.",
        scope=("src/list",),
        source="AI draft",
        proposed_by="ai",
    )
    doc = library.doc("coding_standard")
    pending_before_accept = doc.status != "active" and doc.version == 0
    accepted = library.accept_change(change.id, reviewer="human-reviewer", note="approved")
    active_after_accept = accepted.is_active and accepted.version == 1
    scope_loaded = "coding_standard" in {
        item.id for item in library.active_specs_for("src/list/export.py")
    }
    scope_excluded = library.active_specs_for("docs/guide.md") == []
    return (
        f"initial_active={initial_active}; pending_before_accept={pending_before_accept}; "
        f"active_after_accept={active_after_accept}; version={accepted.version}; "
        f"scope_loaded={scope_loaded}; scope_excluded={scope_excluded}"
    )


def _s7(_: str | None) -> str:
    library = SpecLibrary()
    original = "Original product requirements: export is visible only to users with permission."
    doc = library.import_product_document(
        "product_export_prd", "Export PRD", original, scope=("src/list",)
    )
    ai_rewrite_blocked = False
    try:
        library.propose_change(
            "product_export_prd",
            "AI rewritten product requirements",
            proposed_by="ai",
        )
    except PermissionError:
        ai_rewrite_blocked = True
    return (
        f"product_import_active={doc.is_active}; "
        f"original_text_preserved={doc.content == original}; "
        f"ai_rewrite_blocked={ai_rewrite_blocked}"
    )


def _s8(_: str | None) -> str:
    session = _new_session("S8", scripted_outcomes={"code_review": ["reject", "pass"]})
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    session.approve_current()  # requirement analysis -> dev/review/rework cycle
    artifact = session.artifacts["development"]
    diff = artifact_diff(session, "development", 1, 2)
    return (
        f"development_versions={len(artifact.versions)}; "
        f"diff_contains_feedback={any('Feedback addressed' in line for line in diff)}; "
        f"diff_contains_attempt_2={any('Attempt: 2' in line for line in diff)}; "
        f"code_review_decisions={','.join(attempt_decisions(session, 'code_review'))}"
    )


def _s9(_: str | None) -> str:
    session = _new_session("S9")
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION)
    artifacts_before = len(session.artifacts)
    session.terminate("POC stop requested")
    assert session.current_node_id is not None
    return (
        f"status={session.state.value}; current_node={session.current_node_id}; "
        f"node_status={session.node_states[session.current_node_id].status.value}; "
        f"files_not_rolled_back={session.files_not_rolled_back}; "
        f"artifacts_preserved={artifacts_before}"
    )


def _s10(_: str | None) -> str:
    session = _new_session("S10")
    session.accept_recommended_clarifications()
    session.confirm_start(EXACT_START_CONFIRMATION, skip_nodes=("code_review",))
    session.approve_current()  # requirement analysis -> dev -> skipped review -> integration wait
    _finish_after_integration_wait(session)
    review_status = session.node_states["code_review"].status
    assert review_status == NodeStatus.SKIPPED
    return (
        f"status={session.state.value}; code_review_status={review_status.value}; "
        f"quality={format_quality_coverage(session)}"
    )


def _s11(_: str | None) -> str:
    registry = WorkflowRegistry()
    builtin = load_builtin_workflow()
    registry.register_builtin(builtin)
    copy = registry.copy_builtin("general_ai_team", "my_custom_flow", "My Custom Flow")
    overwrite_blocked = False
    try:
        registry.register_custom(
            copy.copy_as("general_ai_team", "Overwrite Attempt")
        )
    except PermissionError:
        overwrite_blocked = True
    return (
        f"builtin_read_only={builtin.read_only}; copy_id={copy.id}; "
        f"copy_read_only={copy.read_only}; copy_nodes={len(copy.nodes)}; "
        f"builtin_overwrite_blocked={overwrite_blocked}"
    )


_SCENARIO_RUNNERS = {
    "S1": _s1_impl,
    "S2": _s2,
    "S3": _s3,
    "S4": _s4,
    "S5": _s5,
    "S6": _s6,
    "S7": _s7,
    "S8": _s8,
    "S9": _s9,
    "S10": _s10,
    "S11": _s11,
}


def run_scenario(scenario_id: str, *, fault: str | None = None) -> str:
    try:
        runner = _SCENARIO_RUNNERS[scenario_id]
    except KeyError as exc:
        raise KeyError(f"Unknown scenario: {scenario_id}") from exc
    return runner(fault)


def make_case_for(
    scenario: Scenario, *, fault: str | None = None
) -> tuple[EvaluationCase, str]:
    actual = run_scenario(scenario.id, fault=fault)
    case = EvaluationCase(
        input=scenario.input,
        actual_output=actual,
        expected_output=scenario.expected_output,
        tools_called=(),
        expected_tools=scenario.expected_tools,
    )
    return case, actual
