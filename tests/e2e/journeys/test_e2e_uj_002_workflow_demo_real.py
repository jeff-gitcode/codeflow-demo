"""E2E-UJ-002 — happy-path and fault-injected deterministic workflow demos through the dashboard."""

from __future__ import annotations

from pathlib import Path

import pytest
from playwright.sync_api import expect

from codeflow_poc.allure_evidence import AllureCase

pytestmark = pytest.mark.e2e

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = ROOT / "results" / "journey-video" / "e2e-screenshots"
TITLE = "CodeFlow Journey Verification Dashboard"


def _open_dashboard(page, url: str) -> None:
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.get_by_role("heading", name=TITLE).wait_for(timeout=90000)
    page.get_by_role("tab", name="Journey runner").wait_for(timeout=30000)


def test_e2e_uj_002_happy_and_fault_demo_real(dashboard_url, browser):
    shots = EVIDENCE_DIR / "e2e_uj_002"
    shots.mkdir(parents=True, exist_ok=True)
    trace_path = EVIDENCE_DIR / "e2e_uj_002-playwright-trace.zip"
    with AllureCase(
        "E2E-UJ-002 workflow demo: happy path + fault-injected demo real UI journey",
        "journeys.e2e_uj_002_workflow_demo",
        story="E2E-UJ-002",
        parameters={"dashboard": dashboard_url},
    ) as case:
        context = browser.new_context(viewport={"width": 1400, "height": 1000})
        context.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = context.new_page()
        try:
            _open_dashboard(page, dashboard_url)

            page.get_by_role("button", name="Run happy-path demo").click()
            expect(page.get_by_text("happy-path demo: PASSED (exit 0)")).to_be_visible(timeout=120000)
            body = page.locator("body").inner_text()
            assert '"status": "completed"' in body
            assert "acceptance:passed" in body
            p1 = shots / "01-happy-demo-passed.png"
            page.screenshot(path=str(p1), full_page=True)
            case.step("Run real happy-path deterministic demo via dashboard")
            case.attach_screenshot(p1, "happy-path demo PASSED")

            page.get_by_role("button", name="Run fault demo").click()
            expect(page.get_by_text("fault-injected demo: PASSED (exit 0)")).to_be_visible(timeout=120000)
            body = page.locator("body").inner_text()
            assert "acceptance:missing_evidence" in body
            assert "run_evidence:missing_evidence" in body
            p2 = shots / "02-fault-demo-passed.png"
            page.screenshot(path=str(p2), full_page=True)
            case.step("Run real fault-injected deterministic demo via dashboard")
            case.attach_screenshot(p2, "fault-injected demo PASSED")
        finally:
            context.tracing.stop(path=str(trace_path))
            case.attach_playwright_trace(trace_path)
            context.close()
