"""Streamlit Journey Verification Dashboard for the CodeFlow Workflow POC.

Real user-journey surface: runs local probes/demos/gate/regression commands via
real subprocesses, reads real exported run/metrics files, and shows retained
evidence and specification catalog state. No mocked target responses.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st  # noqa: E402

from codeflow_poc.evidence_tools import (  # noqa: E402
    clean_env,
    ensure_regression_runs,
    regression_paths,
    repo_git_info,
    retained_evidence_files,
    run_command,
)
from codeflow_poc.specs import SpecLibrary  # noqa: E402

st.set_page_config(page_title="CodeFlow Journey Verification Dashboard", layout="wide")

st.title("CodeFlow Journey Verification Dashboard")
st.caption(
    "Level B real user-journey surface over the deterministic CodeFlow POC engine: "
    "every button runs a real local subprocess or reads real exported artifacts."
)

with st.sidebar:
    st.header("Environment")
    commit, status = repo_git_info()
    st.write(f"Git commit: `{commit}`")
    st.write(f"Working tree: `{status}`")
    st.write(f"Python: `{sys.version.split()[0]}`")
    st.write(f"DEMO_MODE: `{os.environ.get('DEMO_MODE', 'deterministic')}`")
    st.caption("No model/network calls are made by this POC; evidence is deterministic.")


def _run_action(
    key: str,
    label: str,
    args: list[object],
    *,
    env: Optional[dict[str, str]] = None,
    timeout: float = 240.0,
    expected: tuple[int, ...] = (0,),
) -> None:
    started = time.time()
    try:
        rc, output = run_command(args, env=env, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        rc, output = -1, f"{type(exc).__name__}: {exc}"
    duration = time.time() - started
    st.session_state.setdefault("actions", {})[key] = {
        "label": label,
        "rc": rc,
        "ok": rc in expected,
        "expected": expected,
        "output": output,
        "duration": duration,
    }


def _render_actions(keys: list[str]) -> None:
    actions = st.session_state.get("actions", {})
    for key in keys:
        result = actions.get(key)
        if not result:
            continue
        status_line = (
            f"{result['label']}: PASSED (exit {result['rc']}) in {result['duration']:.1f}s"
            if result["ok"]
            else f"{result['label']}: FAILED (exit {result['rc']}) in {result['duration']:.1f}s"
        )
        if result["ok"]:
            st.success(status_line)
        else:
            st.error(status_line)
        with st.expander(f"Output — {result['label']}", expanded=True):
            st.code(result["output"][-8000:] or "(no output)", language="text")


tab_journey, tab_runs, tab_evidence, tab_regression = st.tabs(
    ["Journey runner", "Runs & metrics", "Evidence & specs", "Regression compare"]
)

with tab_journey:
    st.subheader("Deterministic journey controls")
    st.write(
        "Run real local probes, deterministic demos, scenario suite, and the one-command gate. "
        "All output below comes from actual subprocess execution."
    )
    left, right = st.columns(2)
    with left:
        if st.button("Run target probe", key="btn-probe"):
            _run_action(
                "probe",
                "target probe",
                [sys.executable, "scripts/probe_target.py"],
                timeout=120,
            )
        if st.button("Run happy-path demo", key="btn-demo"):
            _run_action(
                "demo",
                "happy-path demo",
                [sys.executable, "-m", "codeflow_poc", "demo"],
                timeout=120,
            )
    with right:
        if st.button("Run fault demo", key="btn-fault"):
            _run_action(
                "fault",
                "fault-injected demo",
                [
                    sys.executable,
                    "-m",
                    "codeflow_poc",
                    "demo",
                    "--fault",
                    "missing_test_evidence",
                ],
                timeout=120,
            )
        if st.button("Run scenario suite", key="btn-suite"):
            _run_action(
                "suite",
                "scenario suite",
                [
                    sys.executable,
                    "scripts/run_suite.py",
                    "--export",
                    "results/final/run_export.json",
                ],
                timeout=120,
            )
    st.divider()
    if st.button("Run full deterministic gate", key="btn-gate", type="primary"):
        _run_action(
            "gate",
            "full deterministic gate",
            ["bash", "scripts/run_evals.sh"],
            env={"RESULTS_DIR": "results/final"},
            timeout=300,
        )
    _render_actions(["probe", "demo", "fault", "suite", "gate"])

with tab_runs:
    st.subheader("Latest scenario run export")
    run_path = ROOT / "results" / "final" / "run_export.json"
    if run_path.is_file():
        try:
            run_data = json.loads(run_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not parse {run_path}: {exc}")
            run_data = {}
        summary = run_data.get("summary", {}) if isinstance(run_data, dict) else {}
        col1, col2, col3 = st.columns(3)
        col1.metric("Total scenarios", summary.get("total", 0))
        col2.metric("Passed", summary.get("passed", 0))
        col3.metric("Failed", summary.get("failed", 0))
        st.write(
            f"Run summary: total={summary.get('total', 0)}, "
            f"passed={summary.get('passed', 0)}, failed={summary.get('failed', 0)}"
        )
        rows = [
            {
                "scenario": row.get("id"),
                "passed": row.get("passed"),
                "score": row.get("score"),
                "reason": row.get("reason"),
            }
            for row in run_data.get("scenarios", [])
        ]
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)
        st.caption(f"Source: `{run_path.relative_to(ROOT)}`")
    else:
        st.info(
            "No scenario run export yet. Use 'Run scenario suite' or 'Run full deterministic gate'."
        )
    st.divider()
    st.subheader("Specification catalog")
    library = SpecLibrary()
    counts = library.category_counts()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Constraints", counts.get("constraints", 0))
    c2.metric("Architecture", counts.get("architecture", 0))
    c3.metric("Product", counts.get("product", 0))
    c4.metric("Active specs", len(library.active_specs()))
    pending_empty = [doc.id for doc in library.documents() if not doc.is_active]
    st.write(f"Pending/empty specs: {len(pending_empty)}")
    st.write(
        f"Catalog summary: constraints={counts.get('constraints', 0)}, "
        f"architecture={counts.get('architecture', 0)}, product={counts.get('product', 0)}, "
        f"active={len(library.active_specs())}, pending={len(pending_empty)}"
    )
    st.code("\n".join(pending_empty) or "(none)")

with tab_evidence:
    st.subheader("Specification catalog CLI")
    if st.button("Run specs CLI", key="btn-specs"):
        _run_action(
            "specs",
            "specs CLI",
            [sys.executable, "-m", "codeflow_poc", "specs"],
            timeout=60,
        )
    _render_actions(["specs"])
    st.divider()
    st.subheader("Retained evidence snapshots")
    retained = retained_evidence_files()
    if retained:
        st.dataframe(
            [
                {"file": path.name, "bytes": path.stat().st_size}
                for path in retained
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No retained evidence snapshots found.")
    if retained:
        st.write("Retained files: " + ", ".join(path.name for path in retained))
    st.write(
        "Evidence docs: `docs/evidence.md`, `docs/gate-report.md`, "
        "`docs/verification.md`, `docs/test-matrix/traceability.md`."
    )

with tab_regression:
    st.subheader("Regression comparison controls")
    paths = regression_paths()
    if st.button("Prepare regression candidates", key="btn-prep-reg"):
        _run_action(
            "prep-reg",
            "prepare regression candidates",
            [sys.executable, "scripts/prepare_regression_demo.py"],
            timeout=180,
        )
    left, right = st.columns(2)
    with left:
        if st.button("Compare baseline vs faulted", key="btn-cmp-fault"):
            ensured = ensure_regression_runs()
            _run_action(
                "cmp-fault",
                "compare baseline vs faulted",
                [
                    sys.executable,
                    "scripts/compare_runs.py",
                    str(ensured["baseline"].relative_to(ROOT)),
                    str(ensured["faulted"].relative_to(ROOT)),
                ],
                expected=(1,),
                timeout=120,
            )
    with right:
        if st.button("Compare baseline vs reverted", key="btn-cmp-revert"):
            ensured = ensure_regression_runs()
            _run_action(
                "cmp-revert",
                "compare baseline vs reverted",
                [
                    sys.executable,
                    "scripts/compare_runs.py",
                    str(ensured["baseline"].relative_to(ROOT)),
                    str(ensured["reverted"].relative_to(ROOT)),
                ],
                expected=(0,),
                timeout=120,
            )
    _render_actions(["prep-reg", "cmp-fault", "cmp-revert"])
    if all(path.is_file() for path in paths.values()):
        st.caption("Prepared exports:")
        for name, path in paths.items():
            try:
                summary = json.loads(path.read_text(encoding="utf-8")).get("summary", {})
            except Exception:  # noqa: BLE001
                summary = {}
            st.write(f"- `{name}`: {summary}")
