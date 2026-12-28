"""Deterministic requirement card and clarification-card generation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RequirementCard:
    summary: str
    recommended_plan: str
    phasing: str
    size_assessment: str


@dataclass
class ClarificationCard:
    id: str
    question: str
    options: tuple[str, ...]
    recommended: str
    answer: str | None = None

    def is_resolved(self) -> bool:
        return self.answer is not None and bool(str(self.answer).strip())


_TEMPLATES = (
    (
        "scope",
        "What is the delivery scope?",
        ("targeted_change_only", "include_adjacent_refactors"),
        "targeted_change_only",
    ),
    (
        "permission_rule",
        "How should permission be decided?",
        ("role", "data_scope", "role_and_data_scope"),
        "role_and_data_scope",
    ),
    (
        "denial_behavior",
        "What should an unauthorized user experience?",
        ("hide_control", "explicit_message", "hide_control_and_explicit_message"),
        "hide_control_and_explicit_message",
    ),
    (
        "output_contract",
        "What are the output field, format, and error requirements?",
        (
            "visible_fields_existing_format_explicit_errors",
            "new_format",
        ),
        "visible_fields_existing_format_explicit_errors",
    ),
    (
        "acceptance_criteria",
        "What acceptance criteria must gate delivery?",
        ("permission_and_export_contract_checks", "smoke_only"),
        "permission_and_export_contract_checks",
    ),
)


def build_requirement_card(requirement: str, target_path: str | None = None) -> RequirementCard:
    text = requirement.strip()
    return RequirementCard(
        summary=text,
        recommended_plan=(
            "Use the built-in 'General AI Team Collaboration' workflow with human gates "
            "at requirement analysis, integration test, Git authorization, and delivery closure."
        ),
        phasing=(
            "Single reviewable deliverable by default; split only if the scope exceeds "
            f"one reviewable change for {target_path or 'the target path'}."
        ),
        size_assessment="small" if len(text) <= 220 else "medium",
    )


def build_clarification_cards(
    requirement: str, target_path: str | None = None
) -> list[ClarificationCard]:
    _ = requirement, target_path  # Deterministic POC uses stable candidate cards.
    return [
        ClarificationCard(
            id=card_id,
            question=question,
            options=options,
            recommended=recommended,
        )
        for card_id, question, options, recommended in _TEMPLATES
    ]
