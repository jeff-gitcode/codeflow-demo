#!/usr/bin/env python3
"""Sync the canonical template pack into the from-scratch skill bundle."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/assets"
SKILL_LINK_OLD = (
    "../plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/SKILL.md"
)
SKILL_LINK_NEW = "../../SKILL.md"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache")


def _files(base: Path) -> list[Path]:
    return sorted(
        path.relative_to(base)
        for path in base.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


def _expected_prompt(raw: str) -> str:
    if SKILL_LINK_OLD not in raw:
        raise SystemExit(f"Missing expected skill link {SKILL_LINK_OLD!r} in poc-build-prompt.md")
    return raw.replace(SKILL_LINK_OLD, SKILL_LINK_NEW)


def sync() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    shutil.copytree(ROOT / "template", DEST / "template", ignore=IGNORE)
    (DEST / "prompts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "prompts/generate-system-architecture.md",
        DEST / "prompts/generate-system-architecture.md",
    )
    prompt = DEST / "template/poc-build-prompt.md"
    prompt.write_text(
        _expected_prompt(prompt.read_text(encoding="utf-8")),
        encoding="utf-8",
        newline="\n",
    )
    print(f"synced template pack -> {DEST}")


def check() -> int:
    errors: list[str] = []
    src_template = ROOT / "template"
    dst_template = DEST / "template"
    if not dst_template.is_dir():
        print(f"missing bundled template: {dst_template}", file=sys.stderr)
        return 1
    src_files = _files(src_template)
    dst_files = _files(dst_template)
    if dst_files != src_files:
        errors.append(f"bundled file list differs: missing={sorted(set(src_files) - set(dst_files))} extra={sorted(set(dst_files) - set(src_files))}")
    for rel in sorted(set(src_files) & set(dst_files)):
        src_bytes = (src_template / rel).read_bytes()
        dst_bytes = (dst_template / rel).read_bytes()
        if rel == Path("poc-build-prompt.md"):
            src_bytes = _expected_prompt(src_bytes.decode("utf-8")).encode("utf-8")
        if src_bytes != dst_bytes:
            errors.append(f"content differs: {rel}")
    src_prompt = ROOT / "prompts/generate-system-architecture.md"
    dst_prompt = DEST / "prompts/generate-system-architecture.md"
    if not dst_prompt.is_file() or src_prompt.read_bytes() != dst_prompt.read_bytes():
        errors.append("architecture prompt differs or missing")
    top_level = sorted(p.name for p in DEST.iterdir()) if DEST.is_dir() else []
    if top_level != ["prompts", "template"]:
        errors.append(f"unexpected asset entries: {top_level}")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"bundled assets are in sync ({len(dst_files)} template files + architecture prompt)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync/check bundled template assets for the from-scratch skill.")
    parser.add_argument("--check", action="store_true", help="Verify bundle without modifying files")
    args = parser.parse_args()
    if args.check:
        return check()
    sync()
    return check()


if __name__ == "__main__":
    raise SystemExit(main())
