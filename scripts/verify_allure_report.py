#!/usr/bin/env python3
"""Browser-verify Allure single-file/directory reports and the Playwright trace viewer."""

from __future__ import annotations

import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

from codeflow_poc.allure_evidence import summarize_results

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "journey-video" / "allure-results"
REPORT = ROOT / "results" / "journey-video" / "allure-report"
SINGLE = ROOT / "results" / "journey-video" / "allure-report-single.html"
ASSETS = ROOT / "assets" / "screenshots"


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def _open_results_and_first_test(page, url: str, results_label: str) -> None:
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.get_by_text(results_label, exact=True).wait_for(timeout=60000)
    page.get_by_text(results_label, exact=True).click()
    page.get_by_text("user-journey-e2e", exact=True).click()
    page.get_by_text("E2E-UJ-001 readiness: target probe + specs CLI real UI journey", exact=False).first.click()
    page.wait_for_timeout(1200)


def main() -> int:
    if not SINGLE.is_file() or not REPORT.is_dir():
        print("Allure reports missing; run scripts/generate_allure_report.py first.")
        return 1
    ASSETS.mkdir(parents=True, exist_ok=True)
    summary = summarize_results(RESULTS)
    results_label = f"Results {summary['total']}"
    summary_text = f"{summary['passed']} passed (100% of all tests)"

    handler = functools.partial(_QuietHandler, directory=str(REPORT))
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            # 1) standalone single-file report via file://
            page = browser.new_page(viewport={"width": 1440, "height": 1000})
            page.goto(SINGLE.resolve().as_uri(), wait_until="domcontentloaded", timeout=60000)
            page.get_by_text(results_label, exact=True).wait_for(timeout=60000)
            body = page.locator("body").inner_text()
            assert summary_text in body, "single-file report summary not found"
            page.screenshot(path=str(ASSETS / "allure-report-verification.png"), full_page=True)
            print(f"single-file report verified: {summary['passed']}/{summary['total']} passed")
            page.close()

            # 2) HTTP-served directory report
            page = browser.new_page(viewport={"width": 1440, "height": 1000})
            page.goto(f"http://127.0.0.1:{port}/", wait_until="domcontentloaded", timeout=60000)
            page.get_by_text(results_label, exact=True).wait_for(timeout=60000)
            body = page.locator("body").inner_text()
            assert summary_text in body, "directory report summary not found"
            page.screenshot(path=str(ASSETS / "allure-report-directory-verification.png"), full_page=True)
            print(f"directory report verified over HTTP: {summary['passed']}/{summary['total']} passed")
            page.close()

            # 3) Playwright trace viewer opened from the trace attachment
            context = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = context.new_page()
            _open_results_and_first_test(page, SINGLE.resolve().as_uri(), results_label)
            assert "application/vnd.allure.playwright-trace" in page.locator("body").inner_text()
            container = page.locator('[data-testid="test-result-attachment"]').filter(
                has_text="playwright-trace.zip"
            ).first
            opener = container.locator("button").first
            with context.expect_page(timeout=20000) as new_page_info:
                opener.click()
            trace_page = new_page_info.value
            trace_page.wait_for_load_state("domcontentloaded", timeout=30000)
            trace_page.wait_for_function(
                "document.title.includes('Playwright Trace Viewer')", timeout=30000
            )
            trace_page.get_by_text("Run target probe", exact=False).first.wait_for(timeout=30000)
            trace_body = trace_page.locator("body").inner_text()
            assert "Run target probe" in trace_body, "trace viewer did not load recorded actions"
            trace_page.screenshot(path=str(ASSETS / "allure-trace-verification.png"), full_page=True)
            print("Playwright Trace Viewer verified:", trace_page.url)
            context.close()
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
