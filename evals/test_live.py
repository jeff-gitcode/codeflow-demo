"""Optional live-model tests using local Ollama (marker `live`; excluded by default)."""

from __future__ import annotations

import pytest

from codeflow_poc.config import get_settings
from codeflow_poc.demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH
from codeflow_poc.live_model import (
    OllamaClient,
    calibrate_judge,
    run_live_role_report,
)

pytestmark = pytest.mark.live


def test_live_models_available_and_chat() -> None:
    client = OllamaClient()
    settings = get_settings()
    models = client.list_models()
    assert settings.live_model in models
    assert settings.live_judge_model in models
    response = client.chat(
        settings.live_model,
        [{"role": "user", "content": "Reply with exactly: OK"}],
        temperature=0.0,
        num_predict=16,
    )
    assert response.content.strip().upper().startswith("OK")
    assert response.duration_s > 0


def test_live_judge_calibration() -> None:
    calibration = calibrate_judge()
    assert calibration.total == 6
    assert calibration.accuracy >= 5 / 6
    assert all(result.verdict in {"pass", "fail"} for result in calibration.results)


def test_live_role_report() -> None:
    report = run_live_role_report(
        "tech_expert", EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH
    )
    assert report.role_id == "tech_expert"
    assert report.duration_s > 0
    assert len(report.content.strip()) >= 20
    text = report.content.lower()
    assert any(term in text for term in ("export", "permission", "check", "list"))


def test_live_multi_role_workflow() -> None:
    from codeflow_poc.demo import (
        EXAMPLE_REQUIREMENT,
        EXAMPLE_TARGET_PATH,
        drive_happy_flow,
    )
    from codeflow_poc.engine import WorkflowSession
    from codeflow_poc.quality import quality_coverage

    settings = get_settings()
    session = WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id="live-workflow-test",
        execution_mode="live",
        live_model=settings.live_model,
    )
    drive_happy_flow(session)
    assert session.execution_mode == "live"
    assert session.state.value == "completed"
    assert len(session.artifacts) == 5
    live_snapshots = [snap for snap in session.prompt_snapshots if snap.model]
    assert len(live_snapshots) == 5
    assert all(snap.model == settings.live_model for snap in live_snapshots)
    assert all((snap.duration_s or 0.0) > 0 for snap in live_snapshots)
    assert all("live model report" in art.current.content.lower() for art in session.artifacts.values())
    assert all(item.status == "passed" for item in quality_coverage(session))
