"""E2E-UJ-004 — real regression compare faulted/reverted journeys through the dashboard."""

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


def test_e2e_uj_004_regression_compare_real(dashboard_url, browser):
    shots = EVIDENCE_DIR / "e2e_uj_004"
    shots.mkdir(parents=True, exist_ok=True)
    trace_path = EVIDENCE_DIR / "e2e_uj_004-playwright-trace.zip"
    with AllureCase(
        "E2E-UJ-004 regression compare: faulted + reverted candidate real UI journey",
        "journeys.e2e_uj_004_regression_compare",
        story="E2E-UJ-004",
        parameters={"dashboard": dashboard_url},
    ) as case:
        context = browser.new_context(viewport={"width": 1400, "height": 1000})
        context.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = context.new_page()
        try:
            _open_dashboard(page, dashboard_url)

            page.get_by_role("tab", name="Regression compare").click()
            page.get_by_role("button", name="Compare baseline vs faulted").click()
            page.get_by_role("tab", name="Regression compare").click()
            expect(page.get_by_text("compare baseline vs faulted: PASSED (exit 1)")).to_be_visible(timeout=120000)
            body = page.locator("body").inner_text()
            assert "REGRESSION: 1 scenario(s) regressed" in body
            assert "S1" in body
            p1 = shots / "01-faulted-compare.png"
            page.screenshot(path=str(p1), full_page=True)
            case.step("Compare baseline vs faulted candidate via dashboard")
            case.attach_screenshot(p1, "faulted compare REGRESSION exit 1")

            page.get_by_role("button", name="Compare baseline vs reverted").click()
            page.get_by_role("tab", name="Regression compare").click()
            expect(page.get_by_text("compare baseline vs reverted: PASSED (exit 0)")).to_be_visible(timeout=120000)
            body = page.locator("body").inner_text()
            assert "OK: no regression" in body
            p2 = shots / "02-reverted-compare.png"
            page.screenshot(path=str(p2), full_page=True)
            case.step("Compare baseline vs reverted candidate via dashboard")
            case.attach_screenshot(p2, "reverted compare no regression exit 0")
        finally:
            context.tracing.stop(path=str(trace_path))
            case.attach_playwright_trace(trace_path)
            context.close()
