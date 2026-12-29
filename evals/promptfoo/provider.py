"""Promptfoo Python provider for the CodeFlow live role-report path."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.live_model import REQUIREMENT_TEXT, run_live_role_report  # noqa: E402


def call_api(prompt: str, options: dict[str, Any], context: dict[str, Any]) -> dict[str, str]:
    """Return one real local-Ollama role report as Promptfoo output.

    Promptfoo renders ``prompt`` for the report, but the application prompt is
    constructed inside ``run_live_role_report`` from the same test variables.
    """
    del prompt
    config = options.get("config", {}) if isinstance(options, dict) else {}
    variables = context.get("vars", {}) if isinstance(context, dict) else {}
    role_id = variables.get("role_id")
    if not role_id:
        return {"error": "Missing role_id variable"}
    requirement = variables.get("requirement") or REQUIREMENT_TEXT
    target_path = variables.get("target_path") or "src/list"
    try:
        report = run_live_role_report(
            str(role_id),
            str(requirement),
            str(target_path),
            model=str(config.get("model")) if config.get("model") else None,
            active_specs=tuple(variables.get("active_specs") or ()),
            feedback=variables.get("feedback"),
        )
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"}
    content = (report.content or "").strip()
    if not content:
        return {"error": "Live role report returned empty output"}
    return {"output": content}
