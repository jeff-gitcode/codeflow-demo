"""Representative scenarios for the CodeFlow workflow POC."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Scenario:
    id: str
    input: str
    expected_output: str
    expected_tools: tuple[str, ...] = ()
    requirement_ids: tuple[str, ...] = ()
    metadata: dict[str, str] = field(default_factory=dict)


SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        id="S1",
        input="Full happy path for the article-inspired export permission requirement",
        expected_output=(
            "status=completed; flow=requirement_analysis,development,code_review,"
            "integration_test,git_commit_authorization,delivery_closure; artifacts=5; "
            "prompt_snapshots=5; quality=gate:passed,artifact:passed,acceptance:passed,"
            "run_evidence:passed; authorization=authorize_commit; rework=0"
        ),
        requirement_ids=("FR-01", "FR-03", "FR-04", "FR-05", "FR-07", "FR-11"),
        metadata={"scenario": "S1", "layer": "end-to-end"},
    ),
    Scenario(
        id="S2",
        input="Clarification and explicit start gate behavior",
        expected_output=(
            "cards=5; unresolved_before=5; requirement_card_plan=True; unresolved_blocked=True; "
            "wrong_phrase_blocked=True; started_after_confirm=True; "
            "first_node=requirement_analysis:waiting_confirmation"
        ),
        requirement_ids=("FR-01", "FR-02"),
        metadata={"scenario": "S2", "layer": "end-to-end"},
    ),
    Scenario(
        id="S3",
        input="Code review rejects once and returns upstream to development",
        expected_output=(
            "status=completed; development_attempts=2; code_review_attempts=2; "
            "code_review_decisions=reject,pass"
        ),
        requirement_ids=("FR-03", "FR-04", "FR-06"),
        metadata={"scenario": "S3", "layer": "end-to-end"},
    ),
    Scenario(
        id="S4",
        input="Integration test rejection returns upstream to development",
        expected_output=(
            "status=completed; development_attempts=2; code_review_attempts=2; "
            "integration_test_attempts=2; integration_test_decisions=return_upstream,approve"
        ),
        requirement_ids=("FR-05", "FR-06"),
        metadata={"scenario": "S4", "layer": "end-to-end"},
    ),
    Scenario(
        id="S5",
        input="Verify-only Git authorization path",
        expected_output=(
            "status=completed; authorization=verify_only; delivery_contains_verify_only=True; "
            "quality=gate:passed,artifact:passed,acceptance:passed,run_evidence:passed"
        ),
        requirement_ids=("FR-07", "FR-11"),
        metadata={"scenario": "S5", "layer": "end-to-end"},
    ),
    Scenario(
        id="S6",
        input="Spec change approval, versioning, empty defaults, and scope matching",
        expected_output=(
            "initial_active=0; pending_before_accept=True; active_after_accept=True; "
            "version=1; scope_loaded=True; scope_excluded=True"
        ),
        requirement_ids=("FR-09", "FR-10"),
        metadata={"scenario": "S6", "layer": "end-to-end"},
    ),
    Scenario(
        id="S7",
        input="Product document preserves original text and blocks AI rewrite",
        expected_output=(
            "product_import_active=True; original_text_preserved=True; ai_rewrite_blocked=True"
        ),
        requirement_ids=("FR-10",),
        metadata={"scenario": "S7", "layer": "end-to-end"},
    ),
    Scenario(
        id="S8",
        input="Artifact version diff after review-driven rework",
        expected_output=(
            "development_versions=2; diff_contains_feedback=True; diff_contains_attempt_2=True; "
            "code_review_decisions=reject,pass"
        ),
        requirement_ids=("FR-06", "FR-12"),
        metadata={"scenario": "S8", "layer": "end-to-end"},
    ),
    Scenario(
        id="S9",
        input="Session termination marks current node failed and preserves artifacts",
        expected_output=(
            "status=terminated; current_node=requirement_analysis; node_status=failed; "
            "files_not_rolled_back=True; artifacts_preserved=1"
        ),
        requirement_ids=("FR-08",),
        metadata={"scenario": "S9", "layer": "end-to-end"},
    ),
    Scenario(
        id="S10",
        input="Skipping code review at start still completes the remaining workflow",
        expected_output=(
            "status=completed; code_review_status=skipped; "
            "quality=gate:passed,artifact:passed,acceptance:passed,run_evidence:passed"
        ),
        requirement_ids=("FR-08", "FR-11"),
        metadata={"scenario": "S10", "layer": "end-to-end"},
    ),
    Scenario(
        id="S11",
        input="Built-in workflow is read-only and copyable to an editable custom workflow",
        expected_output=(
            "builtin_read_only=True; copy_id=my_custom_flow; copy_read_only=False; "
            "copy_nodes=8; builtin_overwrite_blocked=True"
        ),
        requirement_ids=("FR-13",),
        metadata={"scenario": "S11", "layer": "end-to-end"},
    ),
)


def all_scenarios() -> list[Scenario]:
    return list(SCENARIOS)


def by_id(scenario_id: str) -> Scenario:
    for scenario in SCENARIOS:
        if scenario.id == scenario_id:
            return scenario
    raise KeyError(scenario_id)
