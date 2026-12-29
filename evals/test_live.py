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
