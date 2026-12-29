"""Record and verify a real narrated/subtitled journey evidence video + GIF."""

from __future__ import annotations

import asyncio
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request
import wave
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import edge_tts
from playwright.sync_api import expect, sync_playwright

from .allure_evidence import AllureCase, summarize_results

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_RATE = 24000
CHANNELS = 1
LEAD_SILENCE_S = 0.25
CAPTION_GAP_S = 0.35
TRAIL_SILENCE_S = 0.25


def _http_ok(url: str, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:  # noqa: BLE001
        return False


def free_port(preferred: Optional[int] = None) -> int:
    if preferred:
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", preferred))
                return preferred
            except OSError:
                pass
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class StreamlitServer:
    def __init__(self, port: int) -> None:
        self.port = port
        self.url = f"http://127.0.0.1:{port}/"
        self.health_url = f"http://127.0.0.1:{port}/_stcore/health"
        self.proc: Optional[subprocess.Popen] = None

    def start(self, timeout: float = 120.0) -> bool:
        env = os.environ.copy()
        env.setdefault("DEMO_MODE", "deterministic")
        env["RESULTS_DIR"] = "results/final"
        env.pop("DEMO_FAULT", None)
        self.proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "ui/app.py",
                "--server.headless",
                "true",
                "--server.port",
                str(self.port),
                "--server.address",
                "127.0.0.1",
                "--browser.gatherUsageStats",
                "false",
            ],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if _http_ok(self.health_url):
                return True
            if self.proc.poll() is not None:
                return False
            time.sleep(1.0)
        return False

    def stop(self) -> None:
        if self.proc is None:
            return
        try:
            os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
        except Exception:  # noqa: BLE001
            pass
        try:
            self.proc.wait(timeout=8)
        except Exception:  # noqa: BLE001
            try:
                os.killpg(os.getpgid(self.proc.pid), signal.SIGKILL)
            except Exception:  # noqa: BLE001
                pass
        self.proc = None


class StaticServer:
    def __init__(self, directory: Path) -> None:
        directory = Path(directory)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args) -> None:  # noqa: D401
                return

        handler = functools.partial(Quiet, directory=str(directory))
        self.httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> None:
        self.thread.start()

    def stop(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()


def _run_ffmpeg(args: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {' '.join(args)}\n{proc.stderr[-1200:]}")
    return proc


def video_duration_s(path: str | Path) -> float:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(f"ffprobe failed for {path}: {proc.stderr[-500:]}")
    return float(proc.stdout.strip())


def _scroll_full(page, *, pause_ms: int = 160, max_steps: int = 4) -> None:
    try:
        info = page.evaluate(
            """() => {
              const main = document.querySelector('[data-testid="stMain"]');
              const useMain = main && main.scrollHeight > main.clientHeight + 8;
              const scroller = useMain ? main : (document.scrollingElement || document.documentElement);
              window.__journey_scroller = scroller;
              const max = Math.max(0, scroller.scrollHeight - scroller.clientHeight);
              scroller.scrollTop = 0;
              return { max };
            }"""
        )
        max_scroll = int(info.get("max") or 0)
        if max_scroll <= 0:
            return
        steps = min(max_steps, max(2, int(max_scroll / 240) + 1))
        for i in range(1, steps + 1):
            page.evaluate(
                "(y) => { if (window.__journey_scroller) window.__journey_scroller.scrollTop = y; }",
                int(max_scroll * i / steps),
            )
            page.wait_for_timeout(pause_ms)
        page.evaluate(
            "() => { if (window.__journey_scroller) window.__journey_scroller.scrollTop = 0; }"
        )
        page.wait_for_timeout(120)
    except Exception:  # noqa: BLE001
        pass


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "step"


def _record_step(
    page,
    steps: list[dict[str, Any]],
    shots_dir: Path,
    name: str,
    action,
    *,
    pause_s: float = 0.8,
) -> None:
    started = time.perf_counter()
    detail = action()
    elapsed = round(time.perf_counter() - started, 2)
    shot = shots_dir / f"{len(steps) + 1:02d}-{_slug(name)}.png"
    page.screenshot(path=str(shot), full_page=True, animations="disabled")
    steps.append(
        {
            "index": len(steps) + 1,
            "name": name,
            "elapsed_s": elapsed,
            "detail": str(detail or ""),
            "screenshot": str(shot.relative_to(ROOT)) if shot.is_relative_to(ROOT) else str(shot),
        }
    )
    print(f"[step {len(steps)}] {name}: {detail} ({elapsed:.1f}s)", flush=True)
    _scroll_full(page)
    if pause_s > 0:
        page.wait_for_timeout(int(pause_s * 1000))


def _record_video_chapter(
    out_dir: Path,
    chapter: str,
    body_fn,
    *,
    headless: bool = True,
) -> dict[str, Any]:
    video_dir = out_dir / "video" / chapter
    shots_dir = out_dir / "screenshots" / chapter
    for directory in (video_dir, shots_dir):
        directory.mkdir(parents=True, exist_ok=True)
    steps: list[dict[str, Any]] = []
    started = time.perf_counter()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            record_video_dir=str(video_dir),
            record_video_size={"width": 1920, "height": 1080},
        )
        page = context.new_page()
        page.set_default_timeout(60000)
        try:
            body_fn(page, steps, shots_dir)
            video = page.video
        finally:
            context.close()
            browser.close()
        source = Path(video.path())
        raw_path = out_dir / "video" / f"{chapter}-raw.webm"
        shutil.move(str(source), str(raw_path))
    elapsed = round(time.perf_counter() - started, 2)
    metadata = {
        "chapter": chapter,
        "raw_video": str(raw_path.relative_to(ROOT)),
        "duration_s": round(video_duration_s(raw_path), 3),
        "wall_elapsed_s": elapsed,
        "steps": steps,
        "screenshots": [step["screenshot"] for step in steps],
    }
    chapters_dir = out_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    (chapters_dir / f"{chapter}.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[chapter] {chapter}: {metadata['duration_s']:.1f}s, steps={len(steps)}", flush=True)
    return metadata


def record_dashboard_chapter(
    out_dir: Path, streamlit_url: str, *, headless: bool = True, step_pause_s: float = 1.0
) -> dict[str, Any]:
    def body(page, steps, shots_dir):
        def open_dashboard():
            page.goto(streamlit_url, wait_until="domcontentloaded", timeout=60000)
            page.get_by_role("heading", name="CodeFlow Journey Verification Dashboard").wait_for(
                timeout=90000
            )
            page.wait_for_timeout(800)
            return "dashboard loaded"

        _record_step(page, steps, shots_dir, "Open dashboard", open_dashboard)

        def run_probe():
            page.get_by_role("button", name="Run target probe").click()
            expect(page.get_by_text("target probe: PASSED (exit 0)")).to_be_visible(
                timeout=120000
            )
            return "target probe 3/3 checks passed"

        _record_step(page, steps, shots_dir, "Run target probe", run_probe, pause_s=step_pause_s)

        def run_demo():
            page.get_by_role("button", name="Run happy-path demo").click()
            expect(page.get_by_text("happy-path demo: PASSED (exit 0)")).to_be_visible(
                timeout=120000
            )
            body_text = page.locator("body").inner_text()
            assert "acceptance:passed" in body_text
            return "happy-path demo completed; quality passed"

        _record_step(page, steps, shots_dir, "Run happy-path demo", run_demo, pause_s=step_pause_s)

        def run_suite():
            page.get_by_role("button", name="Run scenario suite").click()
            expect(page.get_by_text("scenario suite: PASSED (exit 0)")).to_be_visible(
                timeout=120000
            )
            return "scenario suite 11/11 passed"

        _record_step(page, steps, shots_dir, "Run scenario suite", run_suite, pause_s=step_pause_s)

        def show_metrics():
            page.get_by_role("tab", name="Runs & metrics").click()
            expect(page.get_by_text("Run summary: total=11, passed=11, failed=0")).to_be_visible(
                timeout=30000
            )
            return "run metrics and specification catalog visible"

        _record_step(page, steps, shots_dir, "Runs and metrics", show_metrics, pause_s=step_pause_s)

        def show_evidence():
            page.get_by_role("tab", name="Evidence & specs").click()
            expect(page.get_by_text("Retained evidence snapshots")).to_be_visible(timeout=30000)
            return "retained evidence snapshots visible"

        _record_step(page, steps, shots_dir, "Evidence and specs", show_evidence, pause_s=step_pause_s)

        def compare_faulted():
            page.get_by_role("tab", name="Regression compare").click()
            page.get_by_role("button", name="Compare baseline vs faulted").click()
            page.get_by_role("tab", name="Regression compare").click()
            expect(page.get_by_text("compare baseline vs faulted: PASSED (exit 1)")).to_be_visible(
                timeout=120000
            )
            return "faulted candidate regression detected; exit 1"

        _record_step(page, steps, shots_dir, "Regression compare", compare_faulted, pause_s=step_pause_s)

    return _record_video_chapter(out_dir, "dashboard", body, headless=headless)


def record_allure_chapter(
    out_dir: Path, report_url: str, *, headless: bool = True, step_pause_s: float = 1.0
) -> dict[str, Any]:
    def body(page, steps, shots_dir):
        def open_report():
            page.goto(report_url, wait_until="domcontentloaded", timeout=60000)
            page.get_by_text("Results 4", exact=True).wait_for(timeout=60000)
            page.wait_for_timeout(800)
            return "Allure report overview 4 passed"

        _record_step(page, steps, shots_dir, "Open Allure report", open_report)

        def open_suite():
            page.get_by_text("Results 4", exact=True).click()
            page.get_by_text("user-journey-e2e", exact=True).click()
            page.wait_for_timeout(1000)
            return "user-journey-e2e suite lists four journeys"

        _record_step(page, steps, shots_dir, "Open E2E suite", open_suite, pause_s=step_pause_s)

        def open_detail():
            page.get_by_text(
                "E2E-UJ-001 readiness: target probe + specs CLI real UI journey", exact=False
            ).first.click()
            page.wait_for_timeout(1200)
            body_text = page.locator("body").inner_text()
            assert "application/vnd.allure.playwright-trace" in body_text
            return "test detail shows screenshots and Playwright trace attachment"

        _record_step(page, steps, shots_dir, "Open test detail", open_detail, pause_s=step_pause_s)

    return _record_video_chapter(out_dir, "allure", body, headless=headless)


def write_evidence_gallery_html(out_dir: Path, image_paths: list[Path]) -> Path:
    gallery_dir = out_dir / "gallery"
    gallery_dir.mkdir(parents=True, exist_ok=True)
    cards = []
    for index, source in enumerate(image_paths, start=1):
        dest = gallery_dir / f"{index:02d}-{source.name}"
        shutil.copyfile(source, dest)
        title = source.stem.replace("-", " ").replace("_", " ").title()
        cards.append(
            f'<section class="card"><h2>{index:02d} — {title}</h2>'
            f'<img src="{dest.name}" alt="{title}"></section>'
        )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>CodeFlow POC Evidence Gallery</title>
<style>
body {{ margin:0; background:#0f172a; color:#e2e8f0; font-family:system-ui,sans-serif; }}
header {{ padding:36px 48px 18px; }}
h1 {{ margin:0 0 8px; font-size:38px; }} p {{ margin:0; color:#94a3b8; }}
.grid {{ display:grid; gap:28px; padding:24px 48px 60px; }}
.card {{ background:#1e293b; border:1px solid #334155; border-radius:16px; padding:20px; }}
.card h2 {{ margin:0 0 14px; font-size:22px; color:#67e8f9; }}
.card img {{ width:100%; height:auto; border-radius:10px; border:1px solid #475569; }}
</style></head>
<body><header><h1>CodeFlow POC — Journey Evidence Gallery</h1>
<p>Committed screenshots from real local verification runs (dashboard, Allure report, trace viewer, regression, E2E).</p></header>
<div class="grid">{''.join(cards)}</div></body></html>"""
    output = gallery_dir / "evidence-gallery.html"
    output.write_text(html, encoding="utf-8")
    return output


def record_gallery_chapter(
    out_dir: Path, gallery_html: Path, *, headless: bool = True, step_pause_s: float = 1.0
) -> dict[str, Any]:
    def body(page, steps, shots_dir):
        def open_gallery():
            page.goto(gallery_html.resolve().as_uri(), wait_until="domcontentloaded", timeout=60000)
            page.get_by_role("heading", name="CodeFlow POC — Journey Evidence Gallery").wait_for(
                timeout=30000
            )
            page.wait_for_timeout(800)
            return "evidence gallery opened"

        _record_step(page, steps, shots_dir, "Open evidence gallery", open_gallery, pause_s=step_pause_s)

        def scroll_gallery():
            height = page.evaluate("document.documentElement.scrollHeight")
            viewport = 1080
            steps_count = max(2, min(8, int(height / viewport) + 1))
            for i in range(1, steps_count + 1):
                page.evaluate("(y) => window.scrollTo(0, y)", int((height - viewport) * i / steps_count))
                page.wait_for_timeout(int(step_pause_s * 1000))
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(400)
            return f"scrolled {steps_count} gallery positions"

        _record_step(page, steps, shots_dir, "Scroll evidence gallery", scroll_gallery, pause_s=0.5)

    return _record_video_chapter(out_dir, "gallery", body, headless=headless)


@dataclass
class Caption:
    start: float
    end: float
    text: str


async def _tts_save(text: str, voice: str, path: Path) -> None:
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(path))


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def _vtt_time(seconds: float) -> str:
    return _srt_time(seconds).replace(",", ".")


def write_subtitles(captions: list[Caption], out_dir: Path, stem: str) -> tuple[Path, Path]:
    srt_lines: list[str] = []
    vtt_lines = ["WEBVTT", ""]
    for index, caption in enumerate(captions, start=1):
        srt_lines += [
            str(index),
            f"{_srt_time(caption.start)} --> {_srt_time(caption.end)}",
            caption.text,
            "",
        ]
        vtt_lines += [
            f"{_vtt_time(caption.start)} --> {_vtt_time(caption.end)}",
            caption.text,
            "",
        ]
    srt = out_dir / f"{stem}.srt"
    vtt = out_dir / f"{stem}.vtt"
    srt.write_text("\n".join(srt_lines) + "\n", encoding="utf-8")
    vtt.write_text("\n".join(vtt_lines) + "\n", encoding="utf-8")
    return srt, vtt


def synthesize_chapter_narration(
    out_dir: Path,
    chapter_captions: dict[str, list[str]],
    *,
    voice: str = "en-US-AriaNeural",
) -> dict[str, dict[str, Any]]:
    narration_dir = out_dir / "narration"
    narration_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict[str, Any]] = {}
    gap_frames = int(SAMPLE_RATE * CAPTION_GAP_S)
    lead_frames = int(SAMPLE_RATE * LEAD_SILENCE_S)
    trail_frames = int(SAMPLE_RATE * TRAIL_SILENCE_S)
    for chapter, texts in chapter_captions.items():
        chapter_dir = narration_dir / chapter
        chapter_dir.mkdir(parents=True, exist_ok=True)
        frames: list[bytes] = [b"\x00\x00" * lead_frames]
        cursor = LEAD_SILENCE_S
        caption_timings: list[tuple[float, float, str]] = []
        for index, text in enumerate(texts, start=1):
            mp3 = chapter_dir / f"{index:02d}.mp3"
            wav = chapter_dir / f"{index:02d}.wav"
            asyncio.run(_tts_save(text, voice, mp3))
            _run_ffmpeg(
                [
                    "-y",
                    "-i",
                    str(mp3),
                    "-ar",
                    str(SAMPLE_RATE),
                    "-ac",
                    str(CHANNELS),
                    "-c:a",
                    "pcm_s16le",
                    str(wav),
                ]
            )
            with wave.open(str(wav), "rb") as reader:
                pcm = reader.readframes(reader.getnframes())
                duration = reader.getnframes() / reader.getframerate()
            start = cursor
            end = cursor + duration
            caption_timings.append((start, end, text))
            frames.append(pcm)
            cursor = end
            pad = gap_frames if index < len(texts) else trail_frames
            frames.append(b"\x00\x00" * pad)
            cursor += pad / SAMPLE_RATE
        combined = chapter_dir / "chapter.wav"
        with wave.open(str(combined), "wb") as writer:
            writer.setnchannels(CHANNELS)
            writer.setsampwidth(2)
            writer.setframerate(SAMPLE_RATE)
            writer.writeframes(b"".join(frames))
        results[chapter] = {
            "audio": str(combined.relative_to(ROOT)) if combined.is_relative_to(ROOT) else str(combined),
            "duration_s": round(cursor, 3),
            "captions": [
                {"start": round(s, 3), "end": round(e, 3), "text": text}
                for s, e, text in caption_timings
            ],
        }
        print(f"[narration] {chapter}: {len(texts)} captions, {cursor:.1f}s", flush=True)
    return results


def global_captions(
    chapter_order: list[str],
    chapter_metadata: dict[str, dict[str, Any]],
    narration: dict[str, dict[str, Any]],
) -> list[Caption]:
    captions: list[Caption] = []
    offset = 0.0
    for chapter in chapter_order:
        meta = chapter_metadata[chapter]
        audio = narration[chapter]
        chapter_duration = max(float(meta["duration_s"]), float(audio["duration_s"]))
        for item in audio["captions"]:
            captions.append(
                Caption(
                    start=offset + float(item["start"]),
                    end=offset + float(item["end"]),
                    text=str(item["text"]),
                )
            )
        offset += chapter_duration
    return captions


def combine_and_mux(
    out_dir: Path,
    chapter_order: list[str],
    chapter_metadata: dict[str, dict[str, Any]],
    narration: dict[str, dict[str, Any]],
    captions: list[Caption],
) -> dict[str, Any]:
    chapters_dir = out_dir / "chapters-mp4"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    chapter_parts: list[Path] = []
    chapter_durations: dict[str, float] = {}
    for chapter in chapter_order:
        meta = chapter_metadata[chapter]
        audio = narration[chapter]
        raw_video = ROOT / meta["raw_video"]
        audio_wav = ROOT / audio["audio"]
        video_dur = float(meta["duration_s"])
        audio_dur = float(audio["duration_s"])
        chapter_duration = max(video_dur, audio_dur)
        chapter_durations[chapter] = chapter_duration
        extend = max(0.0, chapter_duration - video_dur)
        vf = (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
        )
        if extend > 0.01:
            vf += f",tpad=stop_mode=clone:stop_duration={extend:.3f}"
        part = chapters_dir / f"{chapter}.mp4"
        _run_ffmpeg(
            [
                "-y",
                "-i",
                str(raw_video),
                "-i",
                str(audio_wav),
                "-filter_complex",
                f"[0:v]{vf}[v];[1:a]apad[a]",
                "-map",
                "[v]",
                "-map",
                "[a]",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                str(CHANNELS),
                "-t",
                f"{chapter_duration:.3f}",
                str(part),
            ]
        )
        chapter_parts.append(part)
    concat_inputs: list[str] = []
    for part in chapter_parts:
        concat_inputs += ["-i", str(part)]
    streams = "".join(f"[{i}:v][{i}:a]" for i in range(len(chapter_parts)))
    concat_path = out_dir / "journey-evidence-concat.mp4"
    _run_ffmpeg(
        [
            "-y",
            *concat_inputs,
            "-filter_complex",
            f"{streams}concat=n={len(chapter_parts)}:v=1:a=1[v][a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            str(CHANNELS),
            "-movflags",
            "+faststart",
            str(concat_path),
        ]
    )
    srt, vtt = write_subtitles(captions, out_dir, "journey-evidence")
    srt_rel = srt.resolve().relative_to(ROOT)
    final_path = out_dir / "journey-evidence-video.mp4"
    _run_ffmpeg(
        [
            "-y",
            "-i",
            str(concat_path),
            "-vf",
            f"subtitles={srt_rel}:force_style='FontSize=12,Outline=1,Shadow=0,MarginV=12'",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(final_path),
        ]
    )
    return {
        "final_video": str(final_path.relative_to(ROOT)),
        "concat_video": str(concat_path.relative_to(ROOT)),
        "srt": str(srt.relative_to(ROOT)),
        "vtt": str(vtt.relative_to(ROOT)),
        "chapter_parts": [str(p.relative_to(ROOT)) for p in chapter_parts],
        "chapter_durations": chapter_durations,
    }


def verify_video(
    path: Path,
    captions: list[Caption],
    *,
    min_duration: float = 30.0,
    expected_width: int = 1920,
    expected_height: int = 1080,
) -> dict[str, Any]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr[-500:]}")
    info = json.loads(proc.stdout)
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not video or not audio:
        raise RuntimeError("video or audio stream missing")
    duration = float(info.get("format", {}).get("duration", 0.0))
    checks = {
        "video_codec_h264": video.get("codec_name") == "h264",
        "resolution_1920x1080": int(video.get("width", 0)) == expected_width
        and int(video.get("height", 0)) == expected_height,
        "audio_codec_aac": audio.get("codec_name") == "aac",
        "audio_mono_24k": int(audio.get("channels", 0)) == 1
        and int(audio.get("sample_rate", 0)) == SAMPLE_RATE,
        "duration_meets_min": duration >= min_duration,
        "captions_present": len(captions) > 0,
    }
    frames_dir = path.parent / "verification" / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_hashes: list[str] = []
    for index, fraction in enumerate((0.1, 0.5, 0.9), start=1):
        out_frame = frames_dir / f"frame-{index}.png"
        _run_ffmpeg(
            [
                "-y",
                "-ss",
                f"{duration * fraction:.2f}",
                "-i",
                str(path),
                "-frames:v",
                "1",
                str(out_frame),
            ]
        )
        frame_hashes.append(hashlib.sha256(out_frame.read_bytes()).hexdigest())
    distinct_frames = len(set(frame_hashes))
    checks["distinct_frames"] = distinct_frames >= 2
    vol = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            "volumedetect",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    max_volume = None
    for line in vol.stderr.splitlines():
        match = re.search(r"max_volume:\s*([-\d.]+)\s*dB", line)
        if match:
            max_volume = float(match.group(1))
    checks["audio_not_silent"] = max_volume is not None and max_volume > -60.0
    result = {
        "path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "duration_s": round(duration, 3),
        "width": int(video.get("width", 0)),
        "height": int(video.get("height", 0)),
        "video_codec": video.get("codec_name"),
        "audio_codec": audio.get("codec_name"),
        "audio_channels": int(audio.get("channels", 0)),
        "audio_sample_rate": int(audio.get("sample_rate", 0)),
        "captions_count": len(captions),
        "distinct_sampled_frames": distinct_frames,
        "max_volume_db": max_volume,
        "size_bytes": path.stat().st_size,
        "checks": checks,
        "passed": all(checks.values()),
    }
    if not result["passed"]:
        failed = [key for key, ok in checks.items() if not ok]
        raise RuntimeError(f"video verification failed: {failed}; result={result}")
    return result


def make_gif(video_path: Path, gif_path: Path, *, fps: int = 4, width: int = 1280, height: int = 720) -> dict[str, Any]:
    gif_path.parent.mkdir(parents=True, exist_ok=True)
    palette = video_path.parent / "palette.png"
    _run_ffmpeg(
        [
            "-y",
            "-i",
            str(video_path),
            "-vf",
            f"fps={fps},scale={width}:{height}:flags=lanczos,palettegen=max_colors=256:stats_mode=diff",
            str(palette),
        ]
    )
    _run_ffmpeg(
        [
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(palette),
            "-lavfi",
            f"[0:v]fps={fps},scale={width}:{height}:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
            "-loop",
            "0",
            str(gif_path),
        ]
    )
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,avg_frame_rate",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(gif_path),
        ],
        capture_output=True,
        text=True,
    )
    info = json.loads(probe.stdout) if probe.returncode == 0 and probe.stdout.strip() else {}
    stream = (info.get("streams") or [{}])[0]
    fmt = info.get("format") or {}
    result = {
        "path": str(gif_path.relative_to(ROOT)) if gif_path.is_relative_to(ROOT) else str(gif_path),
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "fps": stream.get("avg_frame_rate"),
        "duration_s": round(float(fmt.get("duration", 0.0) or 0.0), 3),
        "size_bytes": gif_path.stat().st_size,
    }
    if result["width"] != width or result["height"] != height or result["size_bytes"] <= 0:
        raise RuntimeError(f"GIF verification failed: {result}")
    return result


def extract_poster(video_path: Path, output_path: Path, *, at_seconds: float = 2.0) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    _run_ffmpeg(
        [
            "-y",
            "-ss",
            f"{at_seconds:.2f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            str(output_path),
        ]
    )
    return output_path


def remove_old_video_results(allure_results: Path) -> None:
    for path in sorted(allure_results.glob("*-result.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if data.get("fullName") == "journeys.video_evidence":
            for sibling in allure_results.glob(f"{path.stem}-*"):
                try:
                    sibling.unlink()
                except FileNotFoundError:
                    pass
            try:
                path.unlink()
            except FileNotFoundError:
                pass


def write_video_allure_result(
    out_dir: Path,
    manifest: dict[str, Any],
    poster: Path,
    srt: Path,
    vtt: Path,
    *,
    allure_results: Path,
) -> Path:
    remove_old_video_results(allure_results)
    os.environ["JOURNEY_ALLURE_DIR"] = str(allure_results)
    with AllureCase(
        "Journey evidence video: dashboard + Allure tour + evidence gallery",
        "journeys.video_evidence",
        suite="journey-video",
        story="Journey-Video",
        parameters={
            "duration_s": manifest["video"]["duration_s"],
            "captions": manifest["video"]["captions_count"],
            "gif": manifest["gif"]["path"],
        },
    ) as case:
        case.step("Record dashboard chapter")
        case.step("Record Allure report tour")
        case.step("Record evidence gallery")
        case.step("Synthesize narration, captions, mux and verify")
        case.attach_json(manifest, "evidence-manifest.json")
        case.attach_screenshot(poster, "video poster")
        case.attach_file(srt, "journey-evidence.srt", "application/x-subrip")
        case.attach_file(vtt, "journey-evidence.vtt", "text/vtt")
        result_path = case.results / f"{case.uuid}-result.json"
    return result_path


def write_index_html(out_dir: Path, manifest: dict[str, Any]) -> Path:
    video = manifest["video"]
    gif = manifest["gif"]
    chapters = manifest["chapters"]
    rows = "".join(
        f"<tr><td>{chapter}</td><td>{meta['duration_s']:.1f}s</td>"
        f"<td><code>{meta['raw_video']}</code></td></tr>"
        for chapter, meta in chapters.items()
    )
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>CodeFlow POC Journey Evidence Video</title>
<style>
body {{ font-family:system-ui,sans-serif; margin:32px; color:#0f172a; }}
code {{ background:#f1f5f9; padding:2px 5px; border-radius:4px; }}
table {{ border-collapse:collapse; margin:16px 0; }}
td,th {{ border:1px solid #cbd5e1; padding:6px 10px; text-align:left; }}
video {{ max-width:960px; border:1px solid #94a3b8; }}
</style></head><body>
<h1>CodeFlow POC — Journey Evidence Video</h1>
<p>Generated {manifest['generated_at_utc']} (commit <code>{manifest.get('commit','')}</code>).</p>
<p>Duration <b>{video['duration_s']:.2f}s</b> · 1920×1080 {video['video_codec']} · AAC mono 24 kHz ·
{video['captions_count']} captions · distinct sampled frames {video['distinct_sampled_frames']} ·
max volume {video['max_volume_db']} dB · {video['size_bytes']} bytes.</p>
<video controls src="{video['path']}"></video>
<h2>Chapters</h2><table><tr><th>Chapter</th><th>Recorded duration</th><th>Raw clip</th></tr>{rows}</table>
<h2>Artifacts</h2>
<ul>
<li><a href="{video['path']}">Final MP4</a></li>
<li><a href="{gif['path']}">GIF preview ({gif['width']}×{gif['height']}, {gif['fps']}, {gif['duration_s']:.2f}s, {gif['size_bytes']} bytes)</a></li>
<li><a href="{manifest['subtitles']['srt']}">SRT captions</a> · <a href="{manifest['subtitles']['vtt']}">VTT captions</a></li>
<li><a href="{manifest['poster']}">Poster frame</a></li>
<li><a href="{manifest['allure_report']['directory']}">Allure directory report</a> · <a href="{manifest['allure_report']['single_file']}">Allure single-file report</a></li>
</ul>
<p><b>NOT VERIFIED:</b> hosted CI execution; full-pipeline re-record outside this environment.</p>
</body></html>"""
    path = out_dir / "index.html"
    path.write_text(html, encoding="utf-8")
    return path


def write_summary_md(out_dir: Path, manifest: dict[str, Any]) -> Path:
    video = manifest["video"]
    gif = manifest["gif"]
    lines = [
        "# Journey Evidence Video Summary",
        "",
        f"- Generated: `{manifest['generated_at_utc']}`",
        f"- Commit: `{manifest.get('commit','')}`",
        f"- Final MP4: `{video['path']}` — {video['duration_s']:.2f}s, {video['width']}x{video['height']}, {video['video_codec']}, {video['audio_codec']} mono 24 kHz, max volume {video['max_volume_db']} dB, {video['size_bytes']} bytes",
        f"- Captions: {video['captions_count']} (SRT `{manifest['subtitles']['srt']}`, VTT `{manifest['subtitles']['vtt']}`)",
        f"- Distinct sampled frames: {video['distinct_sampled_frames']}",
        f"- GIF: `{gif['path']}` — {gif['width']}x{gif['height']}, {gif['fps']}, {gif['duration_s']:.2f}s, {gif['size_bytes']} bytes (silent)",
        f"- Allure results: {manifest['allure_report']['results']}",
        f"- Allure directory report: `{manifest['allure_report']['directory']}`",
        f"- Allure single-file report: `{manifest['allure_report']['single_file']}`",
        f"- Browser verification: `{manifest['allure_report']['verification']}`",
        "",
        "## Chapters",
        "",
        "| Chapter | Recorded duration | Raw clip | Screenshots |",
        "|---|---:|---|---:|",
    ]
    for chapter, meta in manifest["chapters"].items():
        lines.append(
            f"| {chapter} | {meta['duration_s']:.2f}s | `{meta['raw_video']}` | {len(meta.get('screenshots', []))} |"
        )
    lines += [
        "",
        "## Limitations",
        "",
        "- Hosted CI execution is NOT VERIFIED.",
        "- Captions and narration are generated from the recorded chapter captions; the video was recorded locally in this environment.",
        "- The Allure trace viewer popup uses `https://trace.playwright.dev/` and requires network.",
        "",
    ]
    path = out_dir / "summary.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
