#!/usr/bin/env python3
"""Generate Allure 3 directory and standalone single-file reports for E2E evidence."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.allure_evidence import (  # noqa: E402
    allure_generate,
    allure_generate_single_file,
    summarize_results,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Allure reports from E2E results.")
    parser.add_argument("--results", default="results/journey-video/allure-results")
    parser.add_argument("--report", default="results/journey-video/allure-report")
    parser.add_argument(
        "--single-file", default="results/journey-video/allure-report-single.html"
    )
    args = parser.parse_args()
    results = ROOT / args.results
    summary = summarize_results(results)
    print("allure results summary:", summary)
    if summary["total"] == 0:
        print("No Allure result files found; run the E2E suite first.")
        return 1
    ok_dir = allure_generate(results, ROOT / args.report)
    ok_single = allure_generate_single_file(results, ROOT / args.single_file)
    return 0 if (ok_dir and ok_single) else 1


if __name__ == "__main__":
    raise SystemExit(main())
