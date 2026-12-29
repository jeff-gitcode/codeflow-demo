#!/usr/bin/env python3
"""Optional local Ollama model probe: availability, live role report, judge calibration."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.config import get_settings  # noqa: E402
from codeflow_poc.demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH, drive_happy_flow  # noqa: E402
from codeflow_poc.engine import WorkflowSession  # noqa: E402
from codeflow_poc.live_model import (  # noqa: E402
    OllamaClient,
    calibrate_judge,
    run_live_role_report,
)
from codeflow_poc.quality import format_quality_coverage, quality_coverage  # noqa: E402


def _ollama_ps() -> str:
    try:
        proc = subprocess.run(
            ["ollama", "ps"], capture_output=True, text=True, timeout=15
        )
        return (proc.stdout or "").strip() if proc.returncode == 0 else ""
    except Exception:  # noqa: BLE001
        return ""


def main() -> int:
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Probe optional local Ollama models.")
    parser.add_argument("--model", default=settings.live_model)
    parser.add_argument("--judge-model", default=settings.live_judge_model)
    parser.add_argument("--ollama-url", default=settings.ollama_url)
    parser.add_argument("--out", default="results/live-model-probe.json")
    args = parser.parse_args()

    client = OllamaClient(args.ollama_url)
    checks: list[dict[str, object]] = []
    models: list[str] = []
    missing: list[str] = []
    try:
        models = client.list_models()
        missing = [m for m in (args.model, args.judge_model) if m not in models]
        checks.append(
            {
                "name": "ollama_models",
                "ok": not missing,
                "detail": f"live={args.model}; judge={args.judge_model}; missing={missing}; available={len(models)}",
            }
        )
    except Exception as exc:  # noqa: BLE001
        checks.append(
            {
                "name": "ollama_models",
                "ok": False,
                "detail": f"{type(exc).__name__}: {exc}",
            }
        )

    report = None
    try:
        report = run_live_role_report(
            "tech_expert",
            EXAMPLE_REQUIREMENT,
            EXAMPLE_TARGET_PATH,
            model=args.model,
            client=client,
        )
        text = report.content.lower()
        ok = len(report.content.strip()) >= 20 and any(
            term in text for term in ("export", "permission", "list", "check")
        )
        checks.append(
            {
                "name": "live_role_report",
                "ok": ok,
                "detail": (
                    f"model={report.model}; duration_s={report.duration_s}; "
                    f"chars={len(report.content)}"
                ),
            }
        )
    except Exception as exc:  # noqa: BLE001
        checks.append(
            {
                "name": "live_role_report",
                "ok": False,
                "detail": f"{type(exc).__name__}: {exc}",
            }
        )

    calibration = None
    try:
        calibration = calibrate_judge(client, model=args.judge_model)
        ok = calibration.total >= 6 and calibration.accuracy >= 5 / 6
        checks.append(
            {
                "name": "judge_calibration",
                "ok": ok,
                "detail": (
                    f"model={calibration.model}; correct={calibration.correct}/{calibration.total}; "
                    f"accuracy={calibration.accuracy:.3f}"
                ),
            }
        )
    except Exception as exc:  # noqa: BLE001
        checks.append(
            {
                "name": "judge_calibration",
                "ok": False,
                "detail": f"{type(exc).__name__}: {exc}",
            }
        )

    live_workflow = None
    try:
        session = WorkflowSession(
            EXAMPLE_REQUIREMENT,
            target_path=EXAMPLE_TARGET_PATH,
            session_id="probe-live-workflow",
            execution_mode="live",
            live_model=args.model,
        )
        drive_happy_flow(session)
        live_snapshots = [snap for snap in session.prompt_snapshots if snap.model is not None]
        ok = (
            session.state.value == "completed"
            and len(session.artifacts) == 5
            and len(live_snapshots) == 5
            and all(snap.model == args.model for snap in live_snapshots)
            and all(item.status == "passed" for item in quality_coverage(session))
        )
        live_workflow = {
            "status": session.state.value,
            "artifacts": len(session.artifacts),
            "live_model_calls": len(live_snapshots),
            "live_model_total_s": round(
                sum(float(snap.duration_s or 0.0) for snap in live_snapshots), 2
            ),
            "quality": format_quality_coverage(session),
        }
        checks.append(
            {
                "name": "live_multi_role_workflow",
                "ok": ok,
                "detail": (
                    f"status={session.state.value}; artifacts={len(session.artifacts)}; "
                    f"role_calls={len(live_snapshots)}; "
                    f"total_s={live_workflow['live_model_total_s']}; "
                    f"quality={live_workflow['quality']}"
                ),
            }
        )
    except Exception as exc:  # noqa: BLE001
        checks.append(
            {
                "name": "live_multi_role_workflow",
                "ok": False,
                "detail": f"{type(exc).__name__}: {exc}",
            }
        )

    passed = sum(1 for check in checks if check["ok"])
    record = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ollama_url": args.ollama_url,
        "requested_models": {"live": args.model, "judge": args.judge_model},
        "available_models": models,
        "missing_models": missing,
        "checks": checks,
        "role_report": asdict(report) if report else None,
        "judge_calibration": asdict(calibration) if calibration else None,
        "live_workflow": live_workflow,
        "ollama_ps": _ollama_ps(),
    }
    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(f"live model probe: {passed}/{len(checks)} checks passed")
    for check in checks:
        print(f"{'PASS' if check['ok'] else 'FAIL'} {check['name']}: {check['detail']}")
    print(f"probe record: {out_path.relative_to(ROOT)}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
