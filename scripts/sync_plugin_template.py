#!/usr/bin/env python3
"""Sync the canonical template pack and reusable prompts into the from-scratch skill bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/assets"
SKILL_LINK_OLD = (
    "../plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch/SKILL.md"
)
SKILL_LINK_NEW = "../../SKILL.md"
MANIFEST_NAME = "pack-manifest.json"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache")


def _files(base: Path) -> list[Path]:
    return sorted(
        path.relative_to(base)
        for path in base.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


def _expected_prompt(relative: Path, raw: str) -> str:
    name = relative.name
    if name == "poc-build-prompt.md":
        if SKILL_LINK_OLD not in raw:
            raise SystemExit(
                f"Missing expected skill link {SKILL_LINK_OLD!r} in {relative}"
            )
        return raw.replace(SKILL_LINK_OLD, SKILL_LINK_NEW)
    if name == "reuse-poc-template.md":
        return raw.replace(SKILL_LINK_OLD, SKILL_LINK_NEW)
    return raw


def _prompt_sources() -> list[Path]:
    return sorted(
        path.relative_to(ROOT / "prompts")
        for path in (ROOT / "prompts").glob("*.md")
        if path.is_file()
    )


def _bundle_digest(base: Path) -> str:
    digest = hashlib.sha256()
    for relative in _files(base):
        if relative.name == MANIFEST_NAME:
            continue
        digest.update(str(relative).replace("\\", "/").encode("utf-8"))
        digest.update(b"\0")
        digest.update((base / relative).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _manifest(base: Path) -> dict[str, object]:
    template_files = _files(base / "template")
    prompt_files = _files(base / "prompts")
    return {
        "schema_version": 1,
        "bundle": "jeff-poc-from-scratch",
        "source": "codeflow-demo",
        "template_file_count": len(template_files),
        "prompt_count": len(prompt_files),
        "prompts": [str(path).replace("\\", "/") for path in prompt_files],
        "bundle_digest": _bundle_digest(base),
    }


def sync() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    shutil.copytree(ROOT / "template", DEST / "template", ignore=IGNORE)
    prompts_dest = DEST / "prompts"
    prompts_dest.mkdir(parents=True, exist_ok=True)
    for relative in _prompt_sources():
        source = ROOT / "prompts" / relative
        expected = _expected_prompt(relative, source.read_text(encoding="utf-8"))
        target = prompts_dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(expected, encoding="utf-8", newline="\n")

    prompt = DEST / "template/poc-build-prompt.md"
    prompt.write_text(
        _expected_prompt(
            Path("poc-build-prompt.md"), prompt.read_text(encoding="utf-8")
        ),
        encoding="utf-8",
        newline="\n",
    )
    manifest = _manifest(DEST)
    (DEST / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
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
        errors.append(
            f"bundled template file list differs: missing={sorted(set(src_files) - set(dst_files))} "
            f"extra={sorted(set(dst_files) - set(src_files))}"
        )
    for rel in sorted(set(src_files) & set(dst_files)):
        src_text = (src_template / rel).read_text(encoding="utf-8")
        expected = _expected_prompt(rel, src_text).encode("utf-8")
        if (dst_template / rel).read_bytes() != expected:
            errors.append(f"template content differs: {rel}")

    src_prompts = _prompt_sources()
    dst_prompts_dir = DEST / "prompts"
    dst_prompts = _files(dst_prompts_dir) if dst_prompts_dir.is_dir() else []
    if dst_prompts != src_prompts:
        errors.append(
            f"bundled prompt list differs: missing={sorted(set(src_prompts) - set(dst_prompts))} "
            f"extra={sorted(set(dst_prompts) - set(src_prompts))}"
        )
    for rel in sorted(set(src_prompts) & set(dst_prompts)):
        src_text = (ROOT / "prompts" / rel).read_text(encoding="utf-8")
        expected = _expected_prompt(rel, src_text).encode("utf-8")
        if (dst_prompts_dir / rel).read_bytes() != expected:
            errors.append(f"prompt content differs: {rel}")

    manifest_path = DEST / MANIFEST_NAME
    expected_top = ["pack-manifest.json", "prompts", "template"]
    top_level = sorted(p.name for p in DEST.iterdir()) if DEST.is_dir() else []
    if top_level != expected_top:
        errors.append(f"unexpected asset entries: {top_level}")
    if not manifest_path.is_file():
        errors.append(f"missing bundle manifest: {MANIFEST_NAME}")
    else:
        try:
            observed = json.loads(manifest_path.read_text(encoding="utf-8"))
            expected_manifest = _manifest(DEST)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid bundle manifest: {exc}")
        else:
            if observed != expected_manifest:
                errors.append("bundle manifest differs from bundled assets; rerun sync")

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    manifest = _manifest(DEST)
    print(
        f"bundled assets are in sync ({manifest['template_file_count']} template files + "
        f"{manifest['prompt_count']} prompts; digest {str(manifest['bundle_digest'])[:12]})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync/check bundled template assets and prompts for the from-scratch skill."
    )
    parser.add_argument("--check", action="store_true", help="Verify bundle without modifying files")
    args = parser.parse_args()
    if args.check:
        return check()
    sync()
    return check()


if __name__ == "__main__":
    raise SystemExit(main())
