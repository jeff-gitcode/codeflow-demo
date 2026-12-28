"""Tests for requirement and clarification cards."""

from __future__ import annotations

from codeflow_poc.clarifications import (
    build_clarification_cards,
    build_requirement_card,
)


def test_build_clarification_cards_include_recommended_answers() -> None:
    cards = build_clarification_cards("Add export with permission checks", "src/list")
    assert len(cards) == 5
    assert [card.id for card in cards] == [
        "scope",
        "permission_rule",
        "denial_behavior",
        "output_contract",
        "acceptance_criteria",
    ]
    assert all(card.options for card in cards)
    assert all(card.recommended in card.options for card in cards)
    assert all(not card.is_resolved() for card in cards)


def test_requirement_card_size_is_deterministic() -> None:
    short = build_requirement_card("small requirement", "src/list")
    long = build_requirement_card("x" * 300, "src/list")
    assert short.size_assessment == "small"
    assert long.size_assessment == "medium"
    assert short.recommended_plan
    assert short.phasing
    assert short.summary == "small requirement"
