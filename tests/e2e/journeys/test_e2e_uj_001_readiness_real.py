"""E2E-UJ-001 — real readiness probe and specs CLI through the live Streamlit dashboard."""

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


def test_e2e_uj_001_readiness_and_specs_real(dashboard_url, browser):
    shots = EVIDENCE_DIR / "e2e_uj_001"
    shots.mkdir(parents=True, exist_ok=True)
    trace_path = EVIDENCE_DIR / "e2e_uj_001-playwright-trace.zip"
    with AllureCase(
        "E2E-UJ-001 readiness: target probe + specs CLI real UI journey",
        "journeys.e2e_uj_001_readiness",
        story="E2E-UJ-001",
        parameters={"dashboard": dashboard_url},
    ) as case:
        context = browser.new_context(viewport={"width": 1400, "height": 1000})
        context.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = context.new_page()
        try:
            _open_dashboard(page, dashboard_url)
            p0 = shots / "01-dashboard.png"
            page.screenshot(path=str(p0), full_page=True)
            case.step("Open real Streamlit Journey Verification Dashboard")
            case.attach_screenshot(p0, "dashboard overview")

            page.get_by_role("button", name="Run target probe").click()
            expect(page.get_by_text("target probe: PASSED (exit 0)")).to_be_visible(timeout=120000)
            expect(page.get_by_text("target probe: 3/3 checks passed")).to_be_visible(timeout=30000)
            p1 = shots / "02-target-probe-passed.png"
            page.screenshot(path=str(p1), full_page=True)
            case.step("Run real target probe via dashboard")
            case.attach_screenshot(p1, "target probe PASSED")

            page.get_by_role("tab", name="Evidence & specs").click()
            page.get_by_role("button", name="Run specs CLI").click()
            page.get_by_role("tab", name="Evidence & specs").click()
            expect(page.get_by_text("specs CLI: PASSED (exit 0)")).to_be_visible(timeout=60000)
            body = page.locator("body").inner_text()
            assert '"constraints": 8' in body
            assert '"architecture": 3' in body
            p2 = shots / "03-specs-cli-passed.png"
            page.screenshot(path=str(p2), full_page=True)
            case.step("Run real specs CLI via dashboard")
            case.attach_screenshot(p2, "specs CLI PASSED")
        finally:
            context.tracing.stop(path=str(trace_path))
            case.attach_playwright_trace(trace_path)
            context.close()
