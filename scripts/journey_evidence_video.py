#!/usr/bin/env python3
"""Record a real narrated/subtitled journey evidence video + GIF for the CodeFlow POC.

Chapters:
  1. Real Streamlit Journey Verification Dashboard (real subprocess controls)
  2. Real Allure 3 report tour (results -> suite -> test detail/attachments)
  3. Evidence gallery of committed screenshots

Outputs: final MP4 (H.264 1920x1080 + AAC narration + burned captions), SRT/VTT,
manifest/index/summary, poster screenshot, GIF preview, and an Allure video result.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from codeflow_poc.allure_evidence import (  # noqa: E402
    allure_generate,
    allure_generate_single_file,
    summarize_results,
)
from codeflow_poc.evidence_tools import ensure_regression_runs  # noqa: E402
from codeflow_poc.journey_video import (  # noqa: E402
    StaticServer,
    StreamlitServer,
    combine_and_mux,
    extract_poster,
    free_port,
    global_captions,
    make_gif,
    record_allure_chapter,
    record_dashboard_chapter,
    record_gallery_chapter,
    remove_old_video_results,
    synthesize_chapter_narration,
    verify_video,
    write_evidence_gallery_html,
    write_index_html,
    write_summary_md,
    write_video_allure_result,
)

CAPTION_TEXTS = {
    "dashboard": [
        "This is the real CodeFlow POC Journey Verification Dashboard. Every button runs a real local subprocess.",
        "The target readiness probe reports three of three checks passed, including the explicit human start gate.",
        "The happy-path deterministic demo reaches completed with all four quality categories passed.",
        "The scenario suite exports eleven passing scenarios for the runs and metrics view.",
        "Runs and metrics shows the exported run summary and the pending specification catalog.",
        "Evidence and specs lists retained evidence snapshots and runs the real specs CLI.",
        "Regression compare catches the faulted candidate with exit code one while the reverted candidate exits zero.",
    ],
    "allure": [
        "The Allure three report shows the four real Playwright user journey results, all passed.",
        "Opening the suite lists the four dashboard journeys, each with screenshots and a Playwright trace.",
        "The test detail shows the attached screenshots and trace with Allure's Playwright trace MIME type.",
    ],
    "gallery": [
        "This evidence gallery collects the committed dashboard, Allure report, trace viewer, and regression screenshots.",
        "Each image comes from a real local verification run with observed commands and outputs.",
    ],
}


def _git_commit() -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except Exception:  # noqa: BLE001
        return ""


def _load_chapters(out_dir: Path) -> dict[str, dict[str, Any]]:
    chapters = {}
    for name in ("dashboard", "allure", "gallery"):
        path = out_dir / "chapters" / f"{name}.json"
        if not path.is_file():
            raise RuntimeError(f"Missing chapter metadata for post-only run: {path}")
        chapters[name] = json.loads(path.read_text(encoding="utf-8"))
    return chapters


def main() -> int:
    parser = argparse.ArgumentParser(description="Record narrated journey evidence video/GIF.")
    parser.add_argument("--out-dir", default="results/journey-video")
    parser.add_argument("--gif", default="assets/journey-evidence-video.gif")
    parser.add_argument("--voice", default="en-US-AriaNeural")
    parser.add_argument("--min-duration", type=float, default=30.0)
    parser.add_argument("--step-pause", type=float, default=0.8)
    parser.add_argument("--post-only", action="store_true", help="Reuse existing raw chapter clips")
    args = parser.parse_args()

    out_dir = (ROOT / args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allure_results = out_dir / "allure-results"
    report_dir = out_dir / "allure-report"
    single_file = out_dir / "allure-report-single.html"

    if not args.post_only:
        remove_old_video_results(allure_results)
        summary = summarize_results(allure_results)
        if summary["total"] != 4:
            print(
                f"Expected 4 real E2E Allure results before recording; found {summary}. "
                "Run the E2E suite first: JOURNEY_ALLURE_DIR=results/journey-video/allure-results "
                "uv run pytest -m e2e tests/e2e -q"
            )
            return 1
        ensure_regression_runs()
        if not allure_generate(allure_results, report_dir):
            print("Failed to generate Allure directory report before video recording.")
            return 1
        streamlit = StreamlitServer(free_port(8515))
        if not streamlit.start():
            print("Streamlit dashboard failed to start for video recording.")
            return 1
        report_server = StaticServer(report_dir)
        report_server.start()
        try:
            gallery_images = sorted((ROOT / "assets" / "screenshots").glob("*.png"))
            gallery_images = [p for p in gallery_images if p.name != "journey-video-poster.png"]
            gallery_html = write_evidence_gallery_html(out_dir, gallery_images)
            record_dashboard_chapter(
                out_dir, streamlit.url, step_pause_s=args.step_pause
            )
            record_allure_chapter(
                out_dir, report_server.base_url, step_pause_s=args.step_pause
            )
            record_gallery_chapter(out_dir, gallery_html, step_pause_s=args.step_pause)
        finally:
            report_server.stop()
            streamlit.stop()

    chapter_metadata = _load_chapters(out_dir)
    chapter_order = ["dashboard", "allure", "gallery"]
    narration = synthesize_chapter_narration(out_dir, CAPTION_TEXTS, voice=args.voice)
    captions = global_captions(chapter_order, chapter_metadata, narration)
    mux = combine_and_mux(out_dir, chapter_order, chapter_metadata, narration, captions)
    final_video = ROOT / mux["final_video"]
    video_verify = verify_video(final_video, captions, min_duration=args.min_duration)
    poster = extract_poster(
        final_video, ROOT / "assets" / "screenshots" / "journey-video-poster.png", at_seconds=2.0
    )
    gif = make_gif(final_video, ROOT / args.gif)

    manifest: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": _git_commit(),
        "min_duration": args.min_duration,
        "voice": args.voice,
        "chapters": {
            name: {
                "duration_s": chapter_metadata[name]["duration_s"],
                "raw_video": chapter_metadata[name]["raw_video"],
                "steps": chapter_metadata[name]["steps"],
                "screenshots": chapter_metadata[name].get("screenshots", []),
            }
            for name in chapter_order
        },
        "narration": {
            name: {
                "audio": narration[name]["audio"],
                "duration_s": narration[name]["duration_s"],
                "captions_count": len(narration[name]["captions"]),
            }
            for name in chapter_order
        },
        "caption_texts": CAPTION_TEXTS,
        "subtitles": {"srt": mux["srt"], "vtt": mux["vtt"]},
        "video": video_verify,
        "gif": gif,
        "poster": str(poster.relative_to(ROOT)),
    }

    result_path = write_video_allure_result(
        out_dir,
        manifest,
        poster,
        ROOT / mux["srt"],
        ROOT / mux["vtt"],
        allure_results=allure_results,
    )
    manifest["allure_video_result"] = str(result_path.relative_to(ROOT))
    if not allure_generate(allure_results, report_dir):
        raise RuntimeError("Allure directory report generation failed after video result")
    if not allure_generate_single_file(allure_results, single_file):
        raise RuntimeError("Allure single-file report generation failed after video result")
    verify_proc = subprocess.run(
        [sys.executable, "scripts/verify_allure_report.py"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        raise RuntimeError(f"Allure report verification failed:\n{verify_proc.stdout}\n{verify_proc.stderr}")
    manifest["allure_report"] = {
        "results": summarize_results(allure_results),
        "directory": str(report_dir.relative_to(ROOT)),
        "single_file": str(single_file.relative_to(ROOT)),
        "verification": (verify_proc.stdout or "").strip(),
    }
    manifest_path = out_dir / "evidence-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    index_path = write_index_html(out_dir, manifest)
    summary_path = write_summary_md(out_dir, manifest)
    print(
        json.dumps(
            {
                "final_video": video_verify["path"],
                "duration_s": video_verify["duration_s"],
                "size_bytes": video_verify["size_bytes"],
                "captions": video_verify["captions_count"],
                "distinct_frames": video_verify["distinct_sampled_frames"],
                "max_volume_db": video_verify["max_volume_db"],
                "gif": gif,
                "allure_results": manifest["allure_report"]["results"],
                "manifest": str(manifest_path.relative_to(ROOT)),
                "index": str(index_path.relative_to(ROOT)),
                "summary": str(summary_path.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
