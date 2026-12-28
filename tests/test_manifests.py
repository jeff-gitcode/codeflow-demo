"""Plugin manifest and retained evidence snapshot tests."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_marketplace_manifest_valid() -> None:
    data = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    assert data["name"] == "codeflow-demo"
    assert len(data["plugins"]) == 1
    plugin = data["plugins"][0]
    assert plugin["name"] == "jeff-codeflow-poc-template"
    source = ROOT / plugin["source"]
    assert source.is_dir()
    assert (source / ".claude-plugin/plugin.json").is_file()


def test_plugin_bundle_manifest_and_files() -> None:
    plugin_dir = ROOT / "plugins/jeff-codeflow-poc-template"
    manifest = json.loads(
        (plugin_dir / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
    )
    assert manifest["name"] == "jeff-codeflow-poc-template"
    assert manifest.get("license") == "MIT"
    required = [
        "README.md",
        "LICENSE",
        ".claude-plugin/icon.png",
        "commands/reuse-poc-template.md",
        "skills/jeff-codeflow-poc-template/SKILL.md",
        "skills/jeff-codeflow-poc-template/references/reuse-prompt.md",
    ]
    assert [item for item in required if not (plugin_dir / item).is_file()] == []
    assert (plugin_dir / ".claude-plugin/icon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_retained_evidence_artifacts() -> None:
    base = ROOT / "results/retained"
    payloads = {
        name: json.loads((base / name).read_text(encoding="utf-8"))
        for name in (
            "run_export.json",
            "regression-baseline.json",
            "regression-faulted.json",
            "regression-reverted.json",
        )
    }
    assert payloads["run_export.json"]["mode"] == "deterministic"
    assert payloads["run_export.json"]["summary"] == {"total": 11, "passed": 11, "failed": 0}
    assert payloads["regression-baseline.json"]["summary"] == {"total": 11, "passed": 11, "failed": 0}
    assert payloads["regression-faulted.json"]["summary"] == {"total": 11, "passed": 10, "failed": 1}
    assert payloads["regression-reverted.json"]["summary"] == {"total": 11, "passed": 11, "failed": 0}
