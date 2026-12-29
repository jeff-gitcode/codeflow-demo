"""Documentation integrity tests for the repository."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache"}


def _markdown_files() -> list[Path]:
    return sorted(
        p
        for p in ROOT.rglob("*.md")
        if not any(part in IGNORED_PARTS for part in p.relative_to(ROOT).parts)
    )


def test_markdown_docs_valid() -> None:
    problems: list[str] = []
    for path in _markdown_files():
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        if sum(1 for line in lines if line.strip().startswith("```")) % 2:
            problems.append(f"{path}: unbalanced code fences")
        i = 0
        while i < len(lines):
            if lines[i].strip().startswith("|"):
                j = i
                block: list[str] = []
                while j < len(lines) and lines[j].strip().startswith("|"):
                    block.append(lines[j])
                    j += 1
                counts = {line.count("|") for line in block}
                if len(counts) != 1:
                    problems.append(f"{path}:{i + 1}: inconsistent table pipes {counts}")
                i = j
            else:
                i += 1
        if re.search(r"\{\{[^}]+\}\}", text):
            problems.append(f"{path}: unresolved double-brace placeholder")
        for match in re.finditer(r"\]\(([^)]+)\)", text):
            target = match.group(1)
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = target.split("#", 1)[0]
            if target and not (path.parent / target).resolve().exists():
                problems.append(f"{path}: broken relative link {target}")
    assert problems == []


def test_required_docs_exist() -> None:
    required = [
        "README.md",
        "AGENTS.md",
        "CLAUDE.md",
        "template/poc-build-prompt.md",
        "template/rebuild-from-scratch.md",
        "template/template-adoption-guide.md",
        "template/starter/README.md",
        "docs/system-architecture.md",
        "docs/evidence.md",
        "docs/gate-report.md",
        "docs/verification.md",
        "docs/gap-analysis-reference-parity.md",
        "docs/implementation-plan.md",
        "docs/test-matrix/traceability.md",
        "docs/user-journey-e2e-plan.md",
        "docs/user-journey-video-evidence.md",
        "docs/live-model-probe.md",
        "assets/journey-evidence-video.gif",
        "results/retained/README.md",
    ]
    missing = [item for item in required if not (ROOT / item).is_file()]
    assert missing == []
    assert len(list((ROOT / "docs/user-journeys").glob("UJ-*.md"))) >= 8
    assert len(list((ROOT / "docs/acceptance-criteria").glob("UJ-*.md"))) >= 8
    assert len(list((ROOT / "prompts").glob("*.md"))) >= 6
