"""Deterministic workflow session engine for the CodeFlow POC."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Sequence

from .clarifications import (
    ClarificationCard,
    RequirementCard,
    build_clarification_cards,
    build_requirement_card,
)
from .faults import fault_applies, validate_fault
from .specs import SpecDocument, SpecLibrary
from .workflows import (
    RoleDefinition,
    WorkflowDefinition,
    WorkflowNode,
    load_builtin_workflow,
    load_roles,
)

EXACT_START_CONFIRMATION = "确认启动 Super Agent"


class NodeStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_CONFIRMATION = "waiting_confirmation"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


class SessionState(str, Enum):
    CLARIFYING = "clarifying"
    READY = "ready"
    RUNNING = "running"
    WAITING_CONFIRMATION = "waiting_confirmation"
    COMPLETED = "completed"
    TERMINATED = "terminated"


class GateError(RuntimeError):
    """Raised when a human gate or workflow invariant is violated."""


@dataclass(frozen=True)
class ArtifactVersion:
    version: int
    attempt: int
    content: str
    evidence_complete: bool = True


@dataclass
class Artifact:
    node_id: str
    role_id: str
    title: str
    versions: list[ArtifactVersion] = field(default_factory=list)

    @property
    def current(self) -> ArtifactVersion:
        if not self.versions:
            raise ValueError(f"Artifact {self.node_id} has no versions")
        return self.versions[-1]


@dataclass(frozen=True)
class PromptSnapshot:
    node_id: str
    role_id: str
    attempt: int
    spec_ids: tuple[str, ...]
    text: str
    model: str | None = None
    duration_s: float | None = None


@dataclass
class NodeAttempt:
    attempt: int
    status: NodeStatus
    decision: str | None = None
    feedback: str | None = None
    artifact_version: int | None = None
    prompt_snapshot: PromptSnapshot | None = None


@dataclass
class NodeState:
    node_id: str
    status: NodeStatus = NodeStatus.PENDING
    attempts: list[NodeAttempt] = field(default_factory=list)

    @property
    def attempt_count(self) -> int:
        return len(self.attempts)

    @property
    def last_attempt(self) -> NodeAttempt | None:
        return self.attempts[-1] if self.attempts else None


@dataclass(frozen=True)
class Event:
    seq: int
    type: str
    node_id: str | None
    detail: str


class WorkflowSession:
    def __init__(
        self,
        requirement: str,
        *,
        target_path: str = "src/app",
        session_id: str = "session-001",
        workflow: WorkflowDefinition | None = None,
        roles: dict[str, RoleDefinition] | None = None,
        spec_library: SpecLibrary | None = None,
        scripted_outcomes: dict[str, Sequence[str]] | None = None,
        fault: str | None = None,
        execution_mode: str = "deterministic",
        live_model: str | None = None,
    ) -> None:
        if not requirement or not requirement.strip():
            raise ValueError("Requirement text is required")
        self.requirement = requirement.strip()
        self.target_path = target_path.strip() if target_path else "."
        self.session_id = session_id
        self.roles = roles if roles is not None else load_roles()
        self.workflow = workflow if workflow is not None else load_builtin_workflow()
        self.workflow.validate(self.roles)
        self.spec_library = spec_library if spec_library is not None else SpecLibrary()
        self.fault = validate_fault(fault)
        if execution_mode not in {"deterministic", "live"}:
            raise ValueError(
                f"Unknown execution_mode {execution_mode!r}; expected deterministic or live"
            )
        self.execution_mode = execution_mode
        if execution_mode == "live":
            from .config import get_settings

            self.live_model = live_model or get_settings().live_model
        else:
            self.live_model = live_model
        self.clarification_cards: list[ClarificationCard] = build_clarification_cards(
            self.requirement, self.target_path
        )
        self.requirement_card: RequirementCard = build_requirement_card(
            self.requirement, self.target_path
        )
        self.state = SessionState.CLARIFYING
        self.start_confirmed = False
        self.skip_nodes: set[str] = set()
        self.node_states: dict[str, NodeState] = {
            node.id: NodeState(node.id) for node in self.workflow.nodes
        }
        self.artifacts: dict[str, Artifact] = {}
        self.prompt_snapshots: list[PromptSnapshot] = []
        self.events: list[Event] = []
        self.current_node_id: str | None = None
        self.git_authorization: str | None = None
        self.termination_note: str | None = None
        self.files_not_rolled_back = False
        self._scripted_outcomes: dict[str, list[str]] = {
            key: list(values) for key, values in (scripted_outcomes or {}).items()
        }
        self._feedback_for_next: dict[str, str] = {}
        self._emit(
            "session_created",
            None,
            f"requirement={self.requirement!r}; target={self.target_path}",
        )

    # ------------------------------------------------------------------ helpers
    def _emit(self, event_type: str, node_id: str | None, detail: str) -> None:
        self.events.append(Event(len(self.events) + 1, event_type, node_id, detail))

    @property
    def clarifications_resolved(self) -> bool:
        return all(card.is_resolved() for card in self.clarification_cards)

    def card(self, card_id: str) -> ClarificationCard:
        for card in self.clarification_cards:
            if card.id == card_id:
                return card
        raise KeyError(f"Unknown clarification card: {card_id}")

    def answer_clarification(self, card_id: str, answer: str) -> ClarificationCard:
        if self.state not in {SessionState.CLARIFYING, SessionState.READY}:
            raise GateError("Clarifications cannot be changed after start")
        value = str(answer).strip()
        if not value:
            raise ValueError("Clarification answer must not be empty")
        card = self.card(card_id)
        card.answer = value
        self._emit("clarification_answered", None, f"card={card_id}; answer={value}")
        if self.clarifications_resolved and self.state == SessionState.CLARIFYING:
            self.state = SessionState.READY
            self._emit("clarifications_resolved", None, "all clarification cards answered")
        return card

    def accept_recommended_clarifications(self) -> None:
        for card in self.clarification_cards:
            if not card.is_resolved():
                self.answer_clarification(card.id, card.recommended)

    def _next_outcome(self, node_id: str) -> str:
        sequence = self._scripted_outcomes.get(node_id)
        if not sequence:
            return "pass"
        return sequence.pop(0)

    def _process_until_blocked_or_done(self, node_id: str | None) -> None:
        while True:
            if node_id is None:
                raise GateError("Workflow advanced to an empty node")
            node = self.workflow.node(node_id)
            if node.type == "start":
                node_id = node.next_on_pass
                continue
            if node.type == "end":
                self.current_node_id = None
                self.state = SessionState.COMPLETED
                self._emit("session_completed", node.id, "all workflow nodes processed")
                return
            if node.id in self.skip_nodes:
                self.node_states[node.id].status = NodeStatus.SKIPPED
                self._emit("node_skipped", node.id, f"node={node.id} skipped by start configuration")
                node_id = node.next_on_pass
                if node_id is None:
                    raise GateError(f"Skipped node {node.id} has no next_on_pass")
                continue

            self.current_node_id = node.id
            self.state = SessionState.RUNNING
            outcome = self._execute_node(node)
            if outcome == "wait":
                self.state = SessionState.WAITING_CONFIRMATION
                return
            if outcome == "auto_reject":
                if node.reject_to is None:
                    raise GateError(f"Rejected node {node.id} has no reject_to target")
                node_id = node.reject_to
                continue
            if outcome == "completed":
                if node.next_on_pass is None:
                    raise GateError(f"Completed node {node.id} has no next_on_pass")
                node_id = node.next_on_pass
                continue
            raise RuntimeError(f"Unknown node outcome: {outcome!r}")

    def _build_prompt_snapshot_text(
        self,
        node: WorkflowNode,
        role: RoleDefinition,
        attempt_no: int,
        active_specs: list[SpecDocument],
        feedback: str | None,
    ) -> str:
        spec_lines = (
            "\n".join(f"- {doc.id} v{doc.version}: {doc.content}" for doc in active_specs)
            if active_specs
            else "- none"
        )
        answers = "\n".join(
            f"- {card.id}: {card.answer}" for card in self.clarification_cards
        )
        return "\n".join(
            [
                f"ROLE: {role.name} ({role.short_name})",
                f"NODE: {node.id} — {node.title}",
                f"ATTEMPT: {attempt_no}",
                f"ENGINE: {role.engine}",
                f"REQUIREMENT: {self.requirement}",
                f"TARGET_PATH: {self.target_path}",
                f"CLARIFICATIONS:\n{answers}",
                f"ACTIVE_SPECS:\n{spec_lines}",
                f"FEEDBACK: {feedback or 'none'}",
            ]
        )

    def _artifact_content(
        self,
        node: WorkflowNode,
        role: RoleDefinition,
        attempt_no: int,
        active_specs: list[SpecDocument],
        feedback: str | None,
        outcome: str,
        live_report: object | None = None,
    ) -> str:
        if live_report is not None:
            live_lines = [
                f"{role.name} live model report ({role.short_name})",
                f"Node: {node.id} — {node.title}",
                f"Attempt: {attempt_no}",
                f"Requirement: {self.requirement}",
                f"Target path: {self.target_path}",
                f"Model: {getattr(live_report, 'model', self.live_model)}",
                f"Duration: {getattr(live_report, 'duration_s', 0)}s",
            ]
            if feedback:
                live_lines.append(f"Feedback addressed: {feedback}")
            if active_specs:
                live_lines.append(
                    "Loaded specs: "
                    + ", ".join(f"{doc.id}@v{doc.version}" for doc in active_specs)
                )
            else:
                live_lines.append("Loaded specs: none")
            if node.id == "code_review":
                live_lines.append(
                    f"Review decision: {'reject' if outcome == 'reject' else 'pass'}"
                )
            if node.id == "integration_test":
                if self.fault == "missing_test_evidence":
                    live_lines.append(
                        "Acceptance criteria: MISSING EVIDENCE (simulated fault)"
                    )
                else:
                    live_lines.append(
                        "Acceptance criteria: PASS (live report; human-confirmation gate)"
                    )
            if node.id == "delivery_closure":
                live_lines.append(
                    f"Git authorization: {self.git_authorization or 'not_recorded'}"
                )
            live_lines.append("Live model report:")
            live_lines.append(str(getattr(live_report, "content", "")).strip())
            return "\n".join(live_lines)
        lines = [
            f"{role.name} report ({role.short_name})",
            f"Node: {node.id} — {node.title}",
            f"Attempt: {attempt_no}",
            f"Requirement: {self.requirement}",
            f"Target path: {self.target_path}",
            f"Engine: {role.engine}",
        ]
        if feedback:
            lines.append(f"Feedback addressed: {feedback}")
        if active_specs:
            lines.append(
                "Loaded specs: " + ", ".join(f"{doc.id}@v{doc.version}" for doc in active_specs)
            )
        else:
            lines.append("Loaded specs: none")

        if node.id == "requirement_analysis":
            lines.extend(
                [
                    f"Requirement card plan: {self.requirement_card.recommended_plan}",
                    f"Phasing: {self.requirement_card.phasing}",
                    f"Size: {self.requirement_card.size_assessment}",
                    "Clarification answers: "
                    + "; ".join(f"{card.id}={card.answer}" for card in self.clarification_cards),
                ]
            )
        elif node.id == "development":
            lines.extend(
                [
                    f"Implementation plan: apply requested change in {self.target_path}",
                    f"Change marker: development attempt {attempt_no}",
                ]
            )
        elif node.id == "code_review":
            decision = "reject" if outcome == "reject" else "pass"
            lines.append(f"Review decision: {decision}")
            if decision == "reject":
                lines.append("Review finding: permission guard or acceptance evidence is incomplete")
            else:
                lines.append("Review checks: requirement/design/implementation/evidence aligned")
        elif node.id == "integration_test":
            lines.append("Test plan: acceptance criteria, integration, end-to-end, regression checks")
            if self.fault == "missing_test_evidence":
                lines.append("Acceptance criteria: MISSING EVIDENCE (simulated fault)")
            else:
                lines.append("Acceptance criteria: PASS")
                lines.append("Acceptance evidence: permission_and_export_contract_checks=PASS")
        elif node.id == "delivery_closure":
            lines.extend(
                [
                    f"Git authorization: {self.git_authorization or 'not_recorded'}",
                    "Delivery receipt: artifacts and test evidence collected",
                ]
            )
        else:
            lines.append("Role output: deterministic POC report")
        return "\n".join(lines)

    def _create_artifact_version(
        self,
        node: WorkflowNode,
        role: RoleDefinition,
        attempt_no: int,
        active_specs: list[SpecDocument],
        feedback: str | None,
        outcome: str,
        live_report: object | None = None,
    ) -> ArtifactVersion:
        artifact = self.artifacts.get(node.id)
        if artifact is None:
            artifact = Artifact(node_id=node.id, role_id=role.id, title=f"{node.title} artifact")
            self.artifacts[node.id] = artifact
        version_no = len(artifact.versions) + 1
        content = self._artifact_content(
            node, role, attempt_no, active_specs, feedback, outcome, live_report
        )
        evidence_complete = not fault_applies(self.fault, node.id)
        version = ArtifactVersion(
            version=version_no,
            attempt=attempt_no,
            content=content,
            evidence_complete=evidence_complete,
        )
        artifact.versions.append(version)
        self._emit(
            "artifact_version_created",
            node.id,
            f"artifact={node.id}; version={version_no}; attempt={attempt_no}",
        )
        return version

    def _execute_node(self, node: WorkflowNode) -> str:
        state = self.node_states[node.id]
        attempt_no = state.attempt_count + 1
        attempt = NodeAttempt(attempt=attempt_no, status=NodeStatus.RUNNING)
        state.attempts.append(attempt)
        state.status = NodeStatus.RUNNING
        self._emit(
            "node_started",
            node.id,
            f"attempt={attempt_no}; role={node.role or 'condition'}",
        )

        if node.type == "condition":
            attempt.status = NodeStatus.WAITING_CONFIRMATION
            state.status = NodeStatus.WAITING_CONFIRMATION
            self._emit(
                "node_waiting_confirmation",
                node.id,
                f"choices={','.join(node.choices)}",
            )
            return "wait"

        if node.type != "role" or node.role is None:
            raise GateError(f"Node {node.id} is not executable")
        role = self.roles[node.role]
        active_specs = self.spec_library.active_specs_for(self.target_path)
        spec_ids = tuple(doc.id for doc in active_specs)
        feedback = self._feedback_for_next.pop(node.id, None)
        attempt.feedback = feedback

        snapshot_text = self._build_prompt_snapshot_text(
            node, role, attempt_no, active_specs, feedback
        )
        snapshot_model = None
        snapshot_duration = None
        live_report = None
        if self.execution_mode == "live":
            from .live_model import run_live_role_report

            live_report = run_live_role_report(
                role.id,
                self.requirement,
                self.target_path,
                model=self.live_model,
                active_specs=tuple(doc.id for doc in active_specs),
                feedback=feedback,
            )
            snapshot_text += (
                f"\nLIVE_MODEL: {live_report.model}"
                f"\nLIVE_DURATION_S: {live_report.duration_s}"
            )
            snapshot_model = live_report.model
            snapshot_duration = live_report.duration_s
            self._emit(
                "live_model_report_generated",
                node.id,
                f"model={live_report.model}; duration_s={live_report.duration_s}",
            )
        snapshot = PromptSnapshot(
            node_id=node.id,
            role_id=role.id,
            attempt=attempt_no,
            spec_ids=spec_ids,
            text=snapshot_text,
            model=snapshot_model,
            duration_s=snapshot_duration,
        )
        self.prompt_snapshots.append(snapshot)
        attempt.prompt_snapshot = snapshot

        outcome = self._next_outcome(node.id)
        if fault_applies(self.fault, node.id):
            self._emit("fault_applied", node.id, f"fault={self.fault}")
        version = self._create_artifact_version(
            node,
            role,
            attempt_no,
            active_specs,
            feedback,
            outcome if not node.requires_human_confirmation else "pending",
            live_report=live_report,
        )
        attempt.artifact_version = version.version

        if node.requires_human_confirmation:
            attempt.status = NodeStatus.WAITING_CONFIRMATION
            state.status = NodeStatus.WAITING_CONFIRMATION
            self._emit(
                "node_waiting_confirmation",
                node.id,
                f"role={role.short_name}; artifact_version={version.version}",
            )
            return "wait"

        if outcome == "reject" and node.reject_to is not None:
            attempt.status = NodeStatus.FAILED
            attempt.decision = "reject"
            attempt.feedback = f"{node.title} returned upstream on attempt {attempt_no}"
            state.status = NodeStatus.FAILED
            self._emit(
                "node_rejected",
                node.id,
                f"attempt={attempt_no}; returned_to={node.reject_to}; source=auto",
            )
            self._feedback_for_next[
                node.reject_to
            ] = f"{node.id} rejected attempt {attempt_no}: permission guard or acceptance evidence incomplete"
            return "auto_reject"

        attempt.status = NodeStatus.COMPLETED
        attempt.decision = "pass"
        state.status = NodeStatus.COMPLETED
        self._emit(
            "node_completed",
            node.id,
            f"attempt={attempt_no}; artifact_version={version.version}",
        )
        return "completed"

    # ------------------------------------------------------------ human actions
    def confirm_start(
        self, confirmation: str, *, skip_nodes: Sequence[str] = ()
    ) -> None:
        if self.state not in {SessionState.CLARIFYING, SessionState.READY}:
            raise GateError("Session has already started or ended")
        if not self.clarifications_resolved:
            raise GateError("All clarification cards must be resolved before start")
        if str(confirmation).strip() != EXACT_START_CONFIRMATION:
            raise GateError(
                f"Explicit confirmation phrase {EXACT_START_CONFIRMATION!r} is required"
            )
        validated_skips: set[str] = set()
        for node_id in skip_nodes:
            node = self.workflow.node(node_id)
            if node.type != "role" or node.next_on_pass is None:
                raise GateError(f"Node {node_id!r} cannot be skipped")
            validated_skips.add(node_id)
        self.start_confirmed = True
        self.skip_nodes = validated_skips
        self.state = SessionState.RUNNING
        self._emit(
            "start_confirmed",
            None,
            f"confirmation={EXACT_START_CONFIRMATION}; skip_nodes={','.join(sorted(validated_skips))}",
        )
        self._process_until_blocked_or_done(self.workflow.start_node)

    def _require_waiting_role_node(self) -> WorkflowNode:
        if self.state != SessionState.WAITING_CONFIRMATION or self.current_node_id is None:
            raise GateError("No node is waiting for confirmation")
        node = self.workflow.node(self.current_node_id)
        if node.type != "role" or not node.requires_human_confirmation:
            raise GateError(f"Node {node.id} is not a human-confirmed role node")
        return node

    def approve_current(self, feedback: str | None = None) -> None:
        node = self._require_waiting_role_node()
        state = self.node_states[node.id]
        attempt = state.last_attempt
        if attempt is None:
            raise GateError("No attempt available to approve")
        attempt.status = NodeStatus.COMPLETED
        attempt.decision = "approve"
        if feedback:
            attempt.feedback = feedback.strip()
        state.status = NodeStatus.COMPLETED
        self._emit(
            "node_approved",
            node.id,
            f"attempt={attempt.attempt}; feedback={feedback or ''}",
        )
        self.state = SessionState.RUNNING
        if node.next_on_pass is None:
            raise GateError(f"Node {node.id} has no next_on_pass")
        self._process_until_blocked_or_done(node.next_on_pass)

    def reject_current(self, feedback: str) -> None:
        node = self._require_waiting_role_node()
        note = str(feedback).strip()
        if not note:
            raise GateError("Feedback is required to reject the current node")
        state = self.node_states[node.id]
        attempt = state.last_attempt
        if attempt is None:
            raise GateError("No attempt available to reject")
        attempt.status = NodeStatus.FAILED
        attempt.decision = "reject"
        attempt.feedback = note
        state.status = NodeStatus.FAILED
        self._emit(
            "node_rejected",
            node.id,
            f"attempt={attempt.attempt}; mode=rerun_current",
        )
        self._feedback_for_next[node.id] = note
        self.state = SessionState.RUNNING
        outcome = self._execute_node(node)
        if outcome == "wait":
            self.state = SessionState.WAITING_CONFIRMATION

    def return_upstream(self, target_node_id: str, feedback: str) -> None:
        node = self._require_waiting_role_node()
        note = str(feedback).strip()
        if not note:
            raise GateError("Feedback is required to return upstream")
        if node.reject_to is None or node.reject_to != target_node_id:
            raise GateError(
                f"Node {node.id} cannot return to {target_node_id!r}; allowed target is {node.reject_to!r}"
            )
        state = self.node_states[node.id]
        attempt = state.last_attempt
        if attempt is None:
            raise GateError("No attempt available to return upstream")
        attempt.status = NodeStatus.FAILED
        attempt.decision = "return_upstream"
        attempt.feedback = note
        state.status = NodeStatus.FAILED
        self._emit(
            "node_returned_upstream",
            node.id,
            f"attempt={attempt.attempt}; target={target_node_id}",
        )
        self._feedback_for_next[target_node_id] = note
        self.state = SessionState.RUNNING
        self._process_until_blocked_or_done(target_node_id)

    def resolve_git_authorization(
        self, choice: str, feedback: str | None = None
    ) -> None:
        if self.state != SessionState.WAITING_CONFIRMATION or self.current_node_id is None:
            raise GateError("No condition node is waiting for confirmation")
        node = self.workflow.node(self.current_node_id)
        if node.type != "condition" or not node.requires_human_confirmation:
            raise GateError(f"Node {node.id} is not a human-confirmed condition gate")
        if choice not in node.choices:
            raise GateError(f"Choice {choice!r} is not allowed; expected one of {node.choices}")
        state = self.node_states[node.id]
        attempt = state.last_attempt
        if attempt is None:
            raise GateError("No condition attempt available")
        attempt.status = NodeStatus.COMPLETED
        attempt.decision = choice
        if feedback:
            attempt.feedback = feedback.strip()
        state.status = NodeStatus.COMPLETED
        self.git_authorization = choice
        self._emit("git_authorization_recorded", node.id, f"choice={choice}")
        next_node = node.branch_target(choice)
        self.state = SessionState.RUNNING
        self._process_until_blocked_or_done(next_node)

    def terminate(self, reason: str = "terminated by user") -> None:
        if self.state in {SessionState.COMPLETED, SessionState.TERMINATED}:
            raise GateError(f"Session is already {self.state.value}")
        note = str(reason).strip() or "terminated by user"
        if self.current_node_id is not None:
            state = self.node_states[self.current_node_id]
            attempt = state.last_attempt
            if attempt is not None and attempt.status in {
                NodeStatus.RUNNING,
                NodeStatus.WAITING_CONFIRMATION,
            }:
                attempt.status = NodeStatus.FAILED
                attempt.decision = "terminated"
            state.status = NodeStatus.FAILED
        self.state = SessionState.TERMINATED
        self.termination_note = note
        self.files_not_rolled_back = True
        self._emit(
            "session_terminated",
            self.current_node_id,
            f"reason={note}; files_not_rolled_back=True",
        )
