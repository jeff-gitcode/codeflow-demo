"""Helpers for real journey UI/tests: subprocesses, evidence paths, and Git info."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Mapping, Optional

ROOT = Path(__file__).resolve().parents[2]


def clean_env(extra: Optional[Mapping[str, str]] = None) -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("DEMO_MODE", "deterministic")
    env.pop("DEMO_FAULT", None)
    if extra:
        env.update(extra)
    return env


def run_command(
    args: list[object],
    *,
    env: Optional[Mapping[str, str]] = None,
    timeout: float = 240.0,
    check: bool = False,
) -> tuple[int, str]:
    proc = subprocess.run(
        [str(arg) for arg in args],
        cwd=str(ROOT),
        env=clean_env(env),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    output = (proc.stdout or "") + (proc.stderr or "")
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(str(a) for a in args)}\n"
            f"{output[-1500:]}"
        )
    return proc.returncode, output


def regression_paths(out_root: Optional[Path] = None) -> dict[str, Path]:
    base = Path(out_root) if out_root else ROOT / "results" / "regression-demo"
    return {
        "baseline": base / "baseline.json",
        "faulted": base / "faulted.json",
        "reverted": base / "reverted.json",
    }


def ensure_regression_runs(out_root: Optional[Path] = None) -> dict[str, Path]:
    paths = regression_paths(out_root)
    if all(path.exists() for path in paths.values()):
        return paths
    args = [sys.executable, "scripts/prepare_regression_demo.py"]
    if out_root is not None:
        args += ["--out-dir", str(out_root)]
    run_command(args, timeout=180, check=True)
    return paths


def repo_git_info() -> tuple[str, str]:
    try:
        rc, out = run_command(["git", "rev-parse", "--short", "HEAD"], timeout=15)
        head = out.strip() if rc == 0 else "unavailable"
        rc, status_out = run_command(["git", "status", "--short"], timeout=15)
        state = "clean" if rc == 0 and not status_out.strip() else "dirty"
        return head, state
    except Exception:  # noqa: BLE001
        return "unavailable", "unknown"


def retained_evidence_files() -> list[Path]:
    base = ROOT / "results" / "retained"
    if not base.is_dir():
        return []
    return sorted(path for path in base.iterdir() if path.is_file())
