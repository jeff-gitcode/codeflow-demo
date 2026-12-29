#!/usr/bin/env python3
"""Run the full five-role workflow with live local Ollama role reports."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.config import get_settings  # noqa: E402
from codeflow_poc.demo import (  # noqa: E402
    EXAMPLE_REQUIREMENT,
    EXAMPLE_TARGET_PATH,
    drive_happy_flow,
)
from codeflow_poc.engine import WorkflowSession  # noqa: E402
from codeflow_poc.quality import (  # noqa: E402
    format_quality_coverage,
    metrics_summary,
    quality_coverage,
)


def main() -> int:
    settings = get_settings()
    parser = argparse.ArgumentParser(description="Run the full live multi-role workflow.")
    parser.add_argument("--model", default=settings.live_model)
    parser.add_argument("--fault", default=None)
    parser.add_argument("--out", default="results/live-workflow.json")
    args = parser.parse_args()

    session = WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id="live-workflow-001",
        execution_mode="live",
        live_model=args.model,
        fault=args.fault,
    )
    drive_happy_flow(session)
    snapshots = session.prompt_snapshots
    live_snapshots = [snap for snap in snapshots if snap.model is not None]
    artifacts = {
        node_id: {
            "chars": len(artifact.current.content),
            "first_line": artifact.current.content.splitlines()[0],
        }
        for node_id, artifact in session.artifacts.items()
    }
    record = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "session_id": session.session_id,
        "execution_mode": session.execution_mode,
        "live_model": args.model,
        "fault": args.fault,
        "status": session.state.value,
        "artifacts": artifacts,
        "prompt_snapshots": len(snapshots),
        "live_model_calls": len(live_snapshots),
        "live_model_calls_by_role": [
            {
                "node_id": snap.node_id,
                "role_id": snap.role_id,
                "model": snap.model,
                "duration_s": snap.duration_s,
            }
            for snap in live_snapshots
        ],
        "live_model_total_s": round(
            sum(float(snap.duration_s or 0.0) for snap in live_snapshots), 2
        ),
        "quality": format_quality_coverage(session),
        "metrics": metrics_summary(session),
    }
    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "status": record["status"],
                "execution_mode": record["execution_mode"],
                "live_model": record["live_model"],
                "artifacts": record["artifacts"],
                "live_model_calls": record["live_model_calls"],
                "live_model_total_s": record["live_model_total_s"],
                "quality": record["quality"],
                "record": str(out_path.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    all_passed = all(item.status == "passed" for item in quality_coverage(session))
    return 0 if session.state.value == "completed" and all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
