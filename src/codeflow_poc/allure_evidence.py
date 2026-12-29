"""Minimal Allure 3 result writer for real E2E journeys and video evidence."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any, Optional

PLAYWRIGHT_TRACE_MIME = "application/vnd.allure.playwright-trace"
ROOT = Path(__file__).resolve().parents[2]


def results_dir() -> Path:
    raw = os.environ.get("JOURNEY_ALLURE_DIR")
    return Path(raw) if raw else ROOT / "results" / "allure-results"


def _copy_attachment(
    results: Path, src: Path, name: str, mime: str, suffix: str = ""
) -> dict[str, Any] | None:
    src = Path(src)
    if not src.exists():
        return None
    target_name = f"{uuid.uuid4()}-attachment{suffix or src.suffix or '.bin'}"
    shutil.copyfile(src, results / target_name)
    return {"name": name, "source": target_name, "type": mime}


class AllureCase:
    """Context manager writing one Allure 3 result JSON for a real journey test."""

    def __init__(
        self,
        name: str,
        full_name: str,
        *,
        suite: str = "user-journey-e2e",
        story: Optional[str] = None,
        parameters: Optional[dict[str, Any]] = None,
        history_id: Optional[str] = None,
    ) -> None:
        self.results = results_dir()
        self.results.mkdir(parents=True, exist_ok=True)
        self.name = name
        self.full_name = full_name
        self.uuid = str(uuid.uuid4())
        self.started_ms = int(time.time() * 1000)
        self.stop_ms: Optional[int] = None
        self.steps: list[dict[str, Any]] = []
        self.attachments: list[dict[str, Any]] = []
        self.labels = [
            {"name": "suite", "value": suite},
            {"name": "framework", "value": "codeflow-poc"},
            {"name": "language", "value": "python"},
        ]
        if story:
            self.labels.append({"name": "story", "value": story})
        self.parameters = [
            {"name": k, "value": str(v)} for k, v in (parameters or {}).items()
        ]
        self.history_id = history_id or hashlib.md5(full_name.encode()).hexdigest()
        self._status = "passed"

    def __enter__(self) -> "AllureCase":
        return self

    def step(self, name: str, *, status: str = "passed") -> None:
        now = int(time.time() * 1000)
        self.steps.append(
            {
                "name": name,
                "status": status,
                "stage": "finished",
                "start": now,
                "stop": now,
                "steps": [],
                "attachments": [],
                "parameters": [],
            }
        )

    def attach_file(
        self, path: Path, name: str, mime: str, *, suffix: str = ""
    ) -> Optional[Path]:
        attach = _copy_attachment(self.results, path, name, mime, suffix)
        if attach is None:
            return None
        self.attachments.append(attach)
        return Path(self.results) / attach["source"]

    def attach_text(self, text: str, name: str, mime: str = "text/plain") -> Path:
        target_name = f"{uuid.uuid4()}-attachment.txt"
        target = self.results / target_name
        target.write_text(text, encoding="utf-8")
        self.attachments.append({"name": name, "source": target_name, "type": mime})
        return target

    def attach_json(self, data: Any, name: str) -> Path:
        target_name = f"{uuid.uuid4()}-attachment.json"
        target = self.results / target_name
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.attachments.append({"name": name, "source": target_name, "type": "application/json"})
        return target

    def attach_playwright_trace(
        self, trace_path: Path, name: str = "playwright-trace.zip"
    ) -> Optional[Path]:
        return self.attach_file(trace_path, name, PLAYWRIGHT_TRACE_MIME, suffix=".zip")

    def attach_screenshot(self, screenshot_path: Path, name: str) -> Optional[Path]:
        return self.attach_file(Path(screenshot_path), name, "image/png", suffix=".png")

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.stop_ms = int(time.time() * 1000)
        if exc is not None:
            self._status = "failed"
        payload: dict[str, Any] = {
            "uuid": self.uuid,
            "historyId": self.history_id,
            "testCaseId": self.history_id,
            "name": self.name,
            "fullName": self.full_name,
            "status": self._status,
            "stage": "finished",
            "start": self.started_ms,
            "stop": self.stop_ms,
            "description": self.name,
            "steps": self.steps,
            "attachments": self.attachments,
            "labels": self.labels,
            "parameters": self.parameters,
        }
        if exc is not None:
            payload["statusDetails"] = {"message": f"{type(exc).__name__}: {exc}"[:500]}
        (self.results / f"{self.uuid}-result.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return False


def _allure_command() -> list[str]:
    candidates: list[str] = []
    env_bin = os.environ.get("ALLURE_BIN")
    if env_bin:
        candidates.append(env_bin)
    candidates.extend(
        [
            shutil.which("allure") or "",
            "/tmp/allurecheck/node_modules/.bin/allure",
            str(ROOT / "node_modules" / ".bin" / "allure"),
        ]
    )
    command = next(([c] for c in candidates if c and Path(c).exists()), None)
    return command or ["npx", "--yes", "allure@3.34.1"]


def summarize_results(results_dir_path: Optional[Path] = None) -> dict[str, int]:
    results = Path(results_dir_path) if results_dir_path else results_dir()
    files = sorted(results.glob("*-result.json"))
    counts = {"total": len(files), "passed": 0, "failed": 0, "broken": 0, "skipped": 0}
    for path in files:
        try:
            status = str(json.loads(path.read_text(encoding="utf-8")).get("status", "unknown"))
        except Exception:  # noqa: BLE001
            status = "broken"
        if status in counts:
            counts[status] += 1
    return counts


def allure_generate(results_dir_path: Optional[Path] = None, report_dir: Optional[Path] = None) -> bool:
    results = Path(results_dir_path) if results_dir_path else results_dir()
    report = Path(report_dir) if report_dir else ROOT / "results" / "allure-report"
    proc = subprocess.run(
        _allure_command() + ["generate", str(results), "-o", str(report), "--clean"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print("[allure] generation failed:", (proc.stderr or proc.stdout)[-600:])
        return False
    print(f"[allure] report generated: {report}")
    return True


def allure_generate_single_file(
    results_dir_path: Optional[Path] = None, output_html: Optional[Path] = None
) -> bool:
    results = Path(results_dir_path) if results_dir_path else results_dir()
    output = Path(output_html) if output_html else ROOT / "results" / "allure-report-single.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run(
            _allure_command() + ["awesome", str(results), "-o", tmp, "--single-file"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        src = Path(tmp) / "index.html"
        if proc.returncode != 0 or not src.exists() or src.stat().st_size == 0:
            print("[allure] single-file generation failed:", (proc.stderr or proc.stdout)[-600:])
            return False
        shutil.copyfile(src, output)
    print(f"[allure] single-file report generated: {output} ({output.stat().st_size} bytes)")
    return True
