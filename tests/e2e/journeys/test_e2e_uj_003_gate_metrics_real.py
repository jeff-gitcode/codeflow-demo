"""E2E-UJ-003 — full deterministic gate and Runs & metrics / evidence views via the dashboard."""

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


def test_e2e_uj_003_gate_and_metrics_real(dashboard_url, browser):
    shots = EVIDENCE_DIR / "e2e_uj_003"
    shots.mkdir(parents=True, exist_ok=True)
    trace_path = EVIDENCE_DIR / "e2e_uj_003-playwright-trace.zip"
    with AllureCase(
        "E2E-UJ-003 gate + runs/metrics + evidence views real UI journey",
        "journeys.e2e_uj_003_gate_metrics",
        story="E2E-UJ-003",
        parameters={"dashboard": dashboard_url},
    ) as case:
        context = browser.new_context(viewport={"width": 1400, "height": 1000})
        context.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = context.new_page()
        try:
            _open_dashboard(page, dashboard_url)

            page.get_by_role("button", name="Run full deterministic gate").click()
            expect(page.get_by_text("full deterministic gate: PASSED (exit 0)")).to_be_visible(timeout=240000)
            body = page.locator("body").inner_text()
            assert "== all demo gates passed ==" in body
            assert "11" in body
            p1 = shots / "01-full-gate-passed.png"
            page.screenshot(path=str(p1), full_page=True)
            case.step("Run real full deterministic gate via dashboard")
            case.attach_screenshot(p1, "full gate PASSED")

            page.get_by_role("tab", name="Runs & metrics").click()
            expect(page.get_by_text("Run summary: total=11, passed=11, failed=0")).to_be_visible(timeout=30000)
            expect(page.get_by_text("Catalog summary: constraints=8, architecture=3, product=0, active=0, pending=11")).to_be_visible(timeout=30000)
            p2 = shots / "02-runs-and-metrics.png"
            page.screenshot(path=str(p2), full_page=True)
            case.step("Inspect real exported run metrics and spec catalog in dashboard")
            case.attach_screenshot(p2, "runs & metrics view")

            page.get_by_role("tab", name="Evidence & specs").click()
            expect(page.get_by_text("Retained evidence snapshots")).to_be_visible(timeout=30000)
            expect(page.get_by_text("Retained files:", exact=False)).to_be_visible(timeout=30000)
            body = page.locator("body").inner_text()
            assert "run_export.json" in body
            p3 = shots / "03-retained-evidence.png"
            page.screenshot(path=str(p3), full_page=True)
            case.step("Inspect retained evidence view in dashboard")
            case.attach_screenshot(p3, "retained evidence view")
        finally:
            context.tracing.stop(path=str(trace_path))
            case.attach_playwright_trace(trace_path)
            context.close()
