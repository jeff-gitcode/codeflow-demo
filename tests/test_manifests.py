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
        "commands/build-poc-from-scratch.md",
        "skills/jeff-codeflow-poc-template/SKILL.md",
        "skills/jeff-codeflow-poc-template/references/reuse-prompt.md",
        "skills/jeff-poc-from-scratch/SKILL.md",
        "skills/jeff-poc-from-scratch/assets/template/poc-build-prompt.md",
        "skills/jeff-poc-from-scratch/assets/template/rebuild-from-scratch.md",
        "skills/jeff-poc-from-scratch/assets/template/template-adoption-guide.md",
        "skills/jeff-poc-from-scratch/assets/template/starter/README.md",
        "skills/jeff-poc-from-scratch/assets/prompts/generate-system-architecture.md",
        "skills/jeff-poc-from-scratch/assets/prompts/generate-docs.md",
        "skills/jeff-poc-from-scratch/assets/prompts/reuse-poc-template.md",
        "skills/jeff-poc-from-scratch/assets/pack-manifest.json",
    ]
    assert [item for item in required if not (plugin_dir / item).is_file()] == []
    assert (plugin_dir / ".claude-plugin/icon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    canonical_template = ROOT / "template"
    bundled_template = plugin_dir / "skills/jeff-poc-from-scratch/assets/template"
    canonical_files = sorted(
        path.relative_to(canonical_template)
        for path in canonical_template.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )
    bundled_files = sorted(
        path.relative_to(bundled_template)
        for path in bundled_template.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )
    assert bundled_files == canonical_files
    skill_link_old = "../plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/SKILL.md"
    for relative in canonical_files:
        canonical_bytes = (canonical_template / relative).read_bytes()
        if relative == Path("poc-build-prompt.md"):
            canonical_bytes = canonical_bytes.decode("utf-8").replace(skill_link_old, "../../SKILL.md").encode("utf-8")
        assert (bundled_template / relative).read_bytes() == canonical_bytes
    skill_link_old = "../plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/SKILL.md"
    skill_link_new = "../../SKILL.md"
    canonical_prompts = sorted((ROOT / "prompts").glob("*.md"))
    bundled_prompts_dir = plugin_dir / "skills/jeff-poc-from-scratch/assets/prompts"
    bundled_prompts = sorted(bundled_prompts_dir.glob("*.md"))
    assert [path.name for path in bundled_prompts] == [path.name for path in canonical_prompts]
    assert len(canonical_prompts) == 6
    for canonical_prompt in canonical_prompts:
        expected = canonical_prompt.read_text(encoding="utf-8")
        if canonical_prompt.name == "reuse-poc-template.md":
            expected = expected.replace(skill_link_old, skill_link_new)
        bundled_prompt = bundled_prompts_dir / canonical_prompt.name
        assert bundled_prompt.read_text(encoding="utf-8") == expected

    manifest = json.loads(
        (plugin_dir / "skills/jeff-poc-from-scratch/assets/pack-manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["schema_version"] == 1
    assert manifest["bundle"] == "jeff-poc-from-scratch"
    assert manifest["prompt_count"] == len(canonical_prompts)
    assert manifest["prompts"] == sorted(path.name for path in canonical_prompts)
    assert len(manifest["bundle_digest"]) == 64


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
