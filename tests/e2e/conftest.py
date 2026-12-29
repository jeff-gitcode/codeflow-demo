"""Real browser E2E fixtures: live Streamlit dashboard + Playwright + Allure evidence."""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from codeflow_poc.evidence_tools import clean_env, ensure_regression_runs

ROOT = Path(__file__).resolve().parents[2]
UI_PORT = int(os.environ.get("JOURNEY_UI_PORT", "8511"))
UI_URL = f"http://127.0.0.1:{UI_PORT}"


def _wait_health(url: str, timeout: float = 90.0) -> None:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/_stcore/health", timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001
            last = exc
        time.sleep(1.0)
    raise RuntimeError(f"Streamlit dashboard did not become ready at {url}: {last}")


@pytest.fixture(scope="session")
def dashboard_url() -> str:
    env = clean_env({"DEMO_MODE": "deterministic", "RESULTS_DIR": "results/final"})
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "ui/app.py",
            "--server.headless",
            "true",
            "--server.port",
            str(UI_PORT),
            "--server.address",
            "127.0.0.1",
            "--browser.gatherUsageStats",
            "false",
        ],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        _wait_health(UI_URL)
        yield UI_URL
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture(scope="session", autouse=True)
def ensure_regression_evidence() -> None:
    ensure_regression_runs()
