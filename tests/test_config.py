"""Tests for environment-driven settings."""

from __future__ import annotations

from pathlib import Path

from codeflow_poc.config import get_settings


def test_default_settings(monkeypatch) -> None:
    for name in ("DEMO_MODE", "RESULTS_DIR", "POC_DATA_DIR"):
        monkeypatch.delenv(name, raising=False)
    settings = get_settings()
    assert settings.mode == "deterministic"
    assert settings.thresholds == {"exact_match": 1.0}
    assert settings.data_dir.name == "data"


def test_environment_overrides(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("DEMO_MODE", "deterministic")
    monkeypatch.setenv("RESULTS_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("POC_DATA_DIR", str(tmp_path / "data"))
    settings = get_settings()
    assert settings.results_dir == Path(tmp_path / "out")
    assert settings.data_dir == Path(tmp_path / "data")
