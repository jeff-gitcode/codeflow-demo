# Journey Evidence Video and GIF — Level B Phase 6

- **Date:** 2026-12-28
- **Scope:** Level B Phase 6 walkthrough evidence: real browser-recorded chapters, timed captions, edge-tts narration, ffmpeg H.264/AAC mux, verification manifest, Allure video result, and README GIF.
- **Pipeline:** `scripts/journey_evidence_video.py` + `src/codeflow_poc/journey_video.py`
- **Commands:**
  ```bash
  # Full record + narration + mux + verification + GIF + Allure video result
  uv run python scripts/journey_evidence_video.py --min-duration 30 --step-pause 0.7
  # Reuse existing raw chapter clips and redo narration/captions/mux/verification/GIF/report
  uv run python scripts/journey_evidence_video.py --post-only --min-duration 30 --step-pause 0.7
  ```
- **Chapters:**
  1. `dashboard` — real Streamlit Journey Verification Dashboard: target probe, happy-path demo, scenario suite, Runs & metrics, Evidence & specs, regression compare (34.52 s raw recording, 7 screenshots).
  2. `allure` — real Allure 3 report tour: overview, E2E suite, test detail with trace attachment (7.88 s raw recording, 3 screenshots).
  3. `gallery` — committed screenshots evidence gallery scroll (11.24 s raw recording, 2 screenshots).

## Observed final video

| Property | Observed value |
|---|---|
| Final MP4 | `results/journey-video/journey-evidence-video.mp4` (generated, gitignored) |
| Duration | **83.072 s** |
| Resolution / video codec | 1920×1080, H.264 (`yuv420p`) |
| Audio | AAC, mono, 24 kHz; max volume **-2.0 dB** (non-silent checked) |
| Captions | **12** captions; burned in + `results/journey-video/journey-evidence.srt` + `journey-evidence.vtt` |
| Distinct sampled frames | 3/3 sampled frames distinct (10% / 50% / 90%) |
| File size | 4,030,223 bytes |
| Verification checks | video codec h264, resolution 1920×1080, audio codec aac, mono 24 kHz, duration ≥ 30 s, captions present, distinct frames, audio non-silent — all `True` |

## GIF

| Property | Observed value |
|---|---|
| Path (committed) | `assets/journey-evidence-video.gif` |
| Dimensions / frame rate | 1280×720, 4 fps (`4/1`) |
| Duration / size | 83.0 s, 6,716,256 bytes |
| Audio | Silent |

## Narration and caption chapters

| Chapter | Narration duration | Captions | Raw video duration |
|---|---:|---:|---:|
| dashboard | 48.872 s | 7 | 34.52 s |
| allure | 19.704 s | 3 | 7.88 s |
| gallery | 14.458 s | 2 | 11.24 s |

The final chapter length is `max(raw video duration, narration duration)`, with video extended by clone-frame padding when narration is longer and audio padded when video is longer. The final timeline is 83.072 s.

## Allure and verification

- Allure results after video result: **5/5 passed** (4 real E2E journeys + 1 journey-video result).
- Reports generated: `results/journey-video/allure-report/` and standalone `results/journey-video/allure-report-single.html` (20,332,935 bytes at last generation).
- Browser verification (`scripts/verify_allure_report.py`): single-file report **5/5 passed**, HTTP directory report **5/5 passed**, Playwright Trace Viewer opened from the trace attachment (`trace.playwright.dev`).
- Committed verification screenshots updated: `assets/screenshots/allure-report-verification.png`, `allure-report-directory-verification.png`, `allure-trace-verification.png`, `journey-video-poster.png`.
- Generated manifest/index/summary: `results/journey-video/evidence-manifest.json`, `index.html`, `summary.md`.
- Allure video result: `journeys.video_evidence` result JSON attached to `results/journey-video/allure-results/` (attachments: manifest JSON, poster PNG, SRT/VTT).

## Artifact retention

- **Committed:** `assets/journey-evidence-video.gif`, `assets/screenshots/journey-video-poster.png`, and updated report/trace verification screenshots.
- **Generated/ignored:** `results/journey-video/journey-evidence-video.mp4`, raw chapter WebMs, narration WAVs/MP3s, verification frames, Allure results/reports, manifest/index/summary, and per-chapter screenshots.
- See retention policy in [`docs/build-contract.md`](build-contract.md#evidence-retention-policy).

## Limitations / NOT VERIFIED

- Hosted CI passed run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) for offline/deterministic-gate/live-smoke; video recording itself is local-only and a fresh re-record on another machine is **NOT VERIFIED**.
- A fresh full re-record on another machine/environment is **NOT VERIFIED**; the `--post-only` path was observed in this environment.
- Narration uses edge-tts and requires network; the Allure trace viewer popup uses `trace.playwright.dev` and requires network.
- The final MP4 is generated/ignored; only the GIF, poster, and verification screenshots are committed.

Related: [`docs/user-journey-e2e-plan.md`](user-journey-e2e-plan.md) · [`docs/evidence.md`](evidence.md) · [`docs/gate-report.md`](gate-report.md) · [`docs/verification.md`](verification.md).
