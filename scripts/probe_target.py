#!/usr/bin/env python3
"""Readiness probe for the CodeFlow workflow POC."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.demo import EXAMPLE_REQUIREMENT, EXAMPLE_TARGET_PATH, run_example  # noqa: E402
from codeflow_poc.engine import EXACT_START_CONFIRMATION, GateError, WorkflowSession  # noqa: E402
from codeflow_poc.quality import quality_coverage  # noqa: E402
from codeflow_poc.workflows import load_builtin_workflow, load_roles  # noqa: E402


def main() -> int:
    checks: list[tuple[str, bool, str]] = []

    roles = load_roles()
    workflow = load_builtin_workflow()
    workflow.validate(roles)
    role_nodes = [node.id for node in workflow.nodes if node.type == "role"]
    checks.append(
        (
            "workflow_assets",
            len(roles) == 5
            and len(workflow.nodes) == 8
            and role_nodes
            == [
                "requirement_analysis",
                "development",
                "code_review",
                "integration_test",
                "delivery_closure",
            ],
            f"roles={len(roles)}; nodes={len(workflow.nodes)}",
        )
    )

    gate_session = WorkflowSession(
        EXAMPLE_REQUIREMENT,
        target_path=EXAMPLE_TARGET_PATH,
        session_id="probe-gate",
    )
    blocked_unresolved = False
    try:
        gate_session.confirm_start(EXACT_START_CONFIRMATION)
    except GateError:
        blocked_unresolved = True
    gate_session.accept_recommended_clarifications()
    blocked_bad_phrase = False
    try:
        gate_session.confirm_start("start")
    except GateError:
        blocked_bad_phrase = True
    checks.append(
        (
            "start_gate",
            blocked_unresolved and blocked_bad_phrase and not gate_session.start_confirmed,
            f"unresolved_blocked={blocked_unresolved}; bad_phrase_blocked={blocked_bad_phrase}",
        )
    )

    happy = run_example(session_id="probe-happy")
    quality_passed = all(item.status == "passed" for item in quality_coverage(happy))
    checks.append(
        (
            "happy_flow",
            happy.state.value == "completed"
            and len(happy.artifacts) == 5
            and len(happy.prompt_snapshots) == 5
            and quality_passed,
            f"state={happy.state.value}; artifacts={len(happy.artifacts)}; quality_passed={quality_passed}",
        )
    )

    failed = [name for name, ok, _ in checks if not ok]
    passed = len(checks) - len(failed)
    print(f"target probe: {passed}/{len(checks)} checks passed")
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
