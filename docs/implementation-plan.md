# Reference-Parity Implementation Plan — CodeFlow POC

- **Status:** Implemented — Level B Phases 0–8 complete (Level A deterministic baseline + UI/E2E/Allure + journey video/GIF + optional local Ollama layer); final verification run 2026-12-29.
- **Phase 0 decision update (2026-12-28):** D-01 = Level A first (Level B deferred pending separate approval); D-02 = move pack to `template/` in Phase 1. Baseline Git initialization, repository instructions, and gate re-verification are the Phase 0 execution items.
- **Phase 1 completion note (2026-12-28):** pack and `starter/` moved to `template/`; all links updated; `DEMO_MODE` enforced by `config._validated_mode` with tests; unused `run_context.py`/`TargetOutput` removed; evidence retention policy recorded. Observed gate: 60 passed, probe 3/3, scenarios 11/11, exit 0.
- **Phase 2 completion note (2026-12-28):** added `docs/user-journeys/UJ-001..008`, `docs/acceptance-criteria/UJ-001..008`, and `docs/test-matrix/traceability.md`; expanded `README.md` (scope, verification/CI, template use, journey links) and `docs/system-architecture.md` (dedicated journey links, clarification/adapter/config sections). Markdown validation: 62 files, 0 problems; gate rerun: 60 passed in 1.40s, probe 3/3, scenarios 11/11, exit 0.
- **Phase 3 completion note (2026-12-28):** added reusable prompt pack (reuse/docs/E2E plan/Playwright/video prompts alongside system-architecture prompt) and plugin/skill bundle (`.claude-plugin/marketplace.json`, `plugins/jeff-codeflow-poc-template/` with skill, command, references, LICENSE, icon). Claude plugin validation passed both manifests; Markdown validation: 71 files, 0 problems; gate remained exit 0 (60 passed in 1.32s, probe 3/3, scenarios 11/11).
- **Phase 4 completion note (2026-12-28):** retained small evidence snapshots under `results/retained/`; added `tests/test_docs.py` and `tests/test_manifests.py`; updated CI with `offline` + `deterministic-gate` jobs and run-export artifact upload; updated retention policy/README. Markdown validation: 72 files, 0 problems; `uv run pytest -q`: 65 passed in 7.37s; gate: 65 passed in 8.11s, probe 3/3, scenarios 11/11, exit 0.
- **Phase 5 completion note (2026-12-28):** Level B Phase 5 implemented real Streamlit dashboard `ui/app.py`, 4 Playwright browser journeys (`tests/e2e/`), Allure evidence helpers/report generation/browser report+trace verification, and committed screenshots. Observed: E2E `4 passed in 83.13s`; Allure results 4/4 passed; single-file + HTTP reports verified `4 passed (100% of all tests)`; Playwright Trace Viewer opened; Markdown validation 73 files, 0 problems; offline `pytest -q` 65 passed/4 deselected; gate exit 0 (65 passed/4 deselected, probe 3/3, scenarios 11/11).
- **Phase 6 completion note (2026-12-28):** Level B Phase 6 implemented narrated/subtitled journey video + GIF pipeline (`journey_video.py`, `journey_evidence_video.py`). Observed: final MP4 83.072 s, 1920×1080 H.264, AAC mono 24 kHz, 12 captions (burned + SRT/VTT), 3/3 distinct sampled frames, max volume -2.0 dB, 4,030,223 bytes; GIF 1280×720, 4 fps, 83.0 s, 6,716,256 bytes; Allure final report 5/5 passed (4 E2E + video); single/HTTP reports verified 5/5; trace viewer opened; Markdown validation: 75 files, 0 problems; offline pytest 65 passed/4 deselected; gate remains exit 0.
- **Phase 7 completion note (2026-12-29):** optional local Ollama live model/eval layer added (`live_model.py`, `probe_live_model.py`, `run_live_evals.sh`, `evals/test_live.py`, CI optional live-smoke skeleton). Observed: probe `3/3 checks passed` (llama3.2:3b role report 6.15s/1,023 chars; qwen2.5:7b judge 6/6 accuracy 1.000); live tests `3 passed in 30.92s` (live runner `3 passed in 34.62s`, final line `== all live model gates passed ==`); default offline pytest 65 passed/7 deselected; gate exit 0 (65 passed/7 deselected, probe 3/3, scenarios 11/11); `ollama ps` qwen2.5:7b 5.4 GB 31%/69% CPU/GPU; Markdown validation 76 files, 0 problems; cloud/full live execution NOT VERIFIED.
- **Phase 8 completion note (2026-12-29):** final verification rerun from Phase 7 commit: offline pytest `65 passed, 7 deselected in 11.49s`; gate exit 0 (`65 passed, 7 deselected in 11.65s`; probe 3/3; scenarios 11/11; final line `== all demo gates passed ==`); regression baseline 11/11 / faulted 10/11 exit 1 / reverted 11/11 exit 0; fresh E2E `4 passed in 62.67s`; Allure final 5/5 passed (single-file 18,478,305 bytes) and both reports + Trace Viewer browser-verified; video post-only 83.072s / 4,028,001 bytes / 12 captions / 3 distinct frames / max volume -2.0 dB, GIF 1280x720 4 fps 83.0s / 6,716,256 bytes; live probe 3/3 (role report 5.52s/1023 chars, judge 6/6), live tests `3 passed in 32.82s` (runner final line `== all live model gates passed ==`); Markdown validation 76 files, 0 problems. Publication: `master` pushed to https://github.com/jeff-gitcode/codeflow-demo; hosted CI run [`52445057269`](https://github.com/jeff-gitcode/codeflow-demo/actions/runs/52445057269) passed `offline`, `deterministic-gate`, and `live-smoke`; no PRs created.
- **Scope update (2026-12-28):** user selected **Level B** after Phase 4; Phases 5–7 are now in scope and will be executed in order while preserving the deterministic Level A gate.
- **Inputs:** [`docs/gap-analysis-reference-parity.md`](gap-analysis-reference-parity.md), [`docs/current-state-spec.md`](current-state-spec.md), [`docs/target-state-spec.md`](target-state-spec.md), [`docs/system-architecture.md`](system-architecture.md), [`docs/build-contract.md`](build-contract.md), [`docs/evidence.md`](evidence.md), and reference repo `/mnt/d/dev/deepeval-demo` (Orca tab `70250177-c38d-4433-9fa0-920960f40918`, `master@1973bd7`).
- **Scope decision gate:** D-01 (Level A vs Level B) must be answered before Phases 5–7; Phase 0 records the decision in `docs/build-contract.md` and `docs/target-state-spec.md`.

## 1. Current → target summary

- **Current at plan creation (before Phase 1):** deterministic CLI/API CodeFlow POC; 58 tests passing; 11/11 scenarios; probe 3/3; gate exit 0; 27 flat docs; no Git, AGENTS/CLAUDE, reusable plugin/skill, UI, E2E, report/video, live models, or retained result artifacts (`docs/evidence.md`).
- **Target Level A (recommended first):** close repository hygiene, config correctness, documentation structure, reusable adoption assets, evidence retention policy, test breadth, and CI skeleton gaps while preserving the fast deterministic gate.
- **Target Level B:** additionally implement UI/dashboard, Playwright E2E, Allure/screenshots/traces, journey video/GIF, and live model/evaluation layers; those phases are gated by explicit decisions and must record actual observed evidence only.

## 2. Ordered phases

| Phase | Prerequisites | Files / components | Tests and verification | Acceptance criteria | Rollback |
|---|---|---|---|---|---|
| **Phase 0 — Baseline and scope decision** | None | Git init + initial commit; `AGENTS.md`; `CLAUDE.md`; update `docs/build-contract.md`, `docs/target-state-spec.md` with D-01/D-02 decisions | `git status --short --branch`; `RESULTS_DIR=results/final bash scripts/run_evals.sh` baseline still passes | Git baseline commit exists; clean tree; gate exits 0; D-01/D-02 recorded | `git reset --soft` / revert initial commit; docs are additive |
| **Phase 1 — Repo hygiene and config correctness** | Phase 0 | Move pack/starter into `template/` (or externally per D-02); update all README/docs links; enforce or remove `DEMO_MODE` in `config.py`/engine; wire or delete `run_context.TargetOutput`; record results-retention policy | Add tests for unsupported `DEMO_MODE` or removal; `uv run pytest -q`; markdown link/table/fence validation; gate | No broken links; single clear repo layout; config behavior tested/documented; gate exits 0 | Revert move/config commit; restore links from Git |
| **Phase 2 — Documentation structure and depth** | Phase 1 | Add `docs/user-journeys/UJ-*.md`; `docs/acceptance-criteria/UJ-*.md`; `docs/test-matrix/traceability.md`; expand `README.md` (reuse, scope/not-applicable, config, evidence, verification/CI, limits); expand `docs/system-architecture.md`; update docs index | Markdown validation; UJ→test→evidence coverage check; gate | Every Part III journey has a dedicated UJ and AC doc; traceability resolves; README structure covers reference sections (scope differences explicit); architecture refreshed with citations | Revert docs commit; no source impact |
| **Phase 3 — Reusable adoption assets** | Phase 1 | Add `prompts/` set: reuse template, docs generator, system-docs generator, UJ/AC/E2E plan, Playwright implementation, video evidence; add `.claude-plugin/marketplace.json` and `plugins/<skill>/` bundle; README reuse section | JSON manifest validation; prompt link/placeholder validation; no secrets/PII; gate unaffected | All prompts linked from README and validated; plugin manifest parses; skill usage documented; no fake claims | Revert assets commit; keep existing `poc-build-prompt.md`/system-architecture prompt |
| **Phase 4 — Evidence artifacts, tests, and CI skeleton** | Phase 1 | Decide and retain small evidence artifacts (e.g. `results/final/run_export.json`, regression JSONs, docs screenshots if any); add docs/config tests; add CI smoke/live job skeleton matching chosen scope | `uv run pytest -q`; gate; workflow YAML syntax; local smoke command run if available; hosted CI either observed or `NOT VERIFIED` | New tests pass; gate exits 0; CI workflow includes offline + applicable smoke job; hosted status honest; retention policy documented | Revert workflow/test commit; generated results remain local/ignored |
| **Phase 5 — Level B: real UI + Playwright E2E + Allure evidence** *(conditional D-01)* | Phases 0–4; D-01 = Level B; D-03 UI stack decision | `ui/app.py` real controls/subprocesses; `tests/e2e/conftest.py`; `tests/e2e/journeys/UJ-*.py`; report/evidence helpers; `docs/user-journey-e2e-plan.md`; `assets/screenshots/` | `uv run pytest -m e2e tests/e2e -q`; browser verify report; trace viewer check; attach screenshots/traces; gate unchanged | Real journeys pass (observed count recorded); report verified in browser; trace viewer opens; screenshots/attachments present; evidence docs updated | Remove UI/E2E/report files and workflow step; return to Level A gate |
| **Phase 6 — Level B: journey video/GIF** *(conditional D-01)* | Phase 5; real UI + E2E available | Video pipeline script/module; caption/narration/mux verification; manifest; `assets/journey-evidence-video.gif`; README video/GIF section | ffprobe/ffmpeg verification; caption count; distinct frame/audio checks; GIF palette/size/fps check; browser screenshot checks | Observed duration/resolution/codecs/audio/captions/file sizes recorded; any un-rerun path marked `NOT VERIFIED`; README embed/regeneration instructions | Remove media outputs/scripts and README embed; keep text evidence |
| **Phase 7 — Level B: live model and evaluation layers** *(conditional D-01)* | Phase 5/6 as needed; D-04 model/provider decision; local model/resource verification | Model-backed adapter behind deterministic interface; local judge/evaluator probes; optional trace/span or multi-turn suites; calibration docs; live smoke CI job | Probe commands exit 0 on labelled good/bad cases; repeatability/latency/resource observations; deterministic gate still passes without model | Only observed outcomes claimed; probe calibration evidence recorded; deterministic default gate preserved; hosted/model limits marked `NOT VERIFIED` | Disable/remove model adapter and probes behind config; deterministic gate remains |
| **Phase 8 — Final verification and publication** | Phases 0–7 applicable | Refresh `docs/system-architecture.md` with `jeff-explore-code-skill`/prompt; update `docs/evidence.md`, `docs/gate-report.md`, `docs/verification.md`, `docs/traceability.md`, `docs/experience.md`, `docs/lessons-learned.md`; update README status; commit; push only if requested | Full gate; regression faulted/reverted compare; Markdown validation; `git status`; optional hosted CI check | Gate exit 0 with exact marker; regression exits 1/0; docs links/tables/fences valid; clean tree; commit hash and push/hosted state reported honestly | Revert final docs/commit; evidence reflects prior commit only if reverted |

## 3. Plan-to-gap traceability

| Plan item | Gap IDs | Scope / requirement | Verification / evidence |
|---|---|---|---|
| P-00 Baseline and decisions | G-01, G-02, D-01, D-02 | Git baseline + agent instructions + scope decision | `git status`, commit hash, gate output, decision in `docs/build-contract.md` |
| P-01 Repo hygiene/config | G-03, G-04, G-17 | Move pack/starter, enforce/remove `DEMO_MODE`, resolve `TargetOutput`, retention policy | link check, config tests, `uv run pytest -q`, gate |
| P-02 Documentation structure/depth | G-05, G-06, G-07 | Dedicated UJ/AC/test-matrix docs; README/system architecture depth | UJ→test matrix, link validation, docs diff, gate |
| P-03 Reusable assets | G-08 | Prompt set + plugin/skill bundle + reuse docs | manifest/prompt validation, README links, no placeholders |
| P-04 Evidence, tests, CI | G-14, G-15, G-16 | Retained evidence policy, config/doc tests, CI smoke skeleton | pytest/gate output, YAML validation, hosted status (`NOT VERIFIED` if unrun) |
| P-05 UI/E2E/report | G-09, G-10, G-11 | Level B conditional: dashboard, real journeys, Allure/screenshots/traces | observed E2E output, browser-verified report, trace/screenshots |
| P-06 Video/GIF | G-12 | Level B conditional: walkthrough video/GIF + captions + README | ffprobe/frame/audio checks, GIF checks, observed output docs |
| P-07 Live models/eval layers | G-13 | Level B conditional: model path, probes, optional evaluation layers | probe exit 0, calibration/latency/resource observations, deterministic gate retained |
| P-08 Final verification | All | Architecture refresh, evidence/traceability, commit/push/hosted status | full gate, regression compare, Markdown validation, clean tree/commit report |

## 4. Affected files map (anticipated)

- **Phase 0:** `.git/`, `AGENTS.md`, `CLAUDE.md`, `docs/build-contract.md`, `docs/target-state-spec.md`, `docs/gap-analysis-reference-parity.md`
- **Phase 1:** top-level pack files (`rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, `starter/`) → `template/` or external; `README.md`; `src/codeflow_poc/config.py`; `src/codeflow_poc/engine.py`; `src/codeflow_poc/run_context.py`; `tests/test_config.py`
- **Phase 2:** `docs/user-journeys/`, `docs/acceptance-criteria/`, `docs/test-matrix/traceability.md`, `README.md`, `docs/system-architecture.md`, `docs/traceability.md`
- **Phase 3:** `prompts/`, `.claude-plugin/marketplace.json`, `plugins/.../`, `README.md`
- **Phase 4:** `results/`, `assets/` (if retained), `.github/workflows/ci.yml`, `tests/`
- **Phase 5:** `ui/app.py`, `tests/e2e/`, `src/codeflow_poc/` evidence/report helpers, `docs/user-journey-e2e-plan.md`, `assets/screenshots/`, `README.md`
- **Phase 6:** video module/script, `assets/journey-evidence-video.gif`, `README.md`, `docs/user-journey-video-evidence.md`
- **Phase 7:** model adapter/judge/rubric/probe modules, `tests/` probes, `docs/runtime-probe.md` / model probe docs, `.github/workflows/ci.yml`
- **Phase 8:** `docs/*.md`, `README.md`, all touched code/tests/config

## 5. Assumptions and open decisions

| ID | Assumption / decision | Impact if not confirmed | Recommendation |
|---|---|---|---|
| D-01 | Level A vs Level B scope | Determines whether Phases 5–7 are in scope; affects effort, dependencies, runtime | Confirm Level A first; approve Level B separately |
| D-02 | Pack relocation destination (`template/` vs external) | Link breakage and repo cleanliness | Move to `template/` or separate pack repo; update links and run validator |
| D-03 | UI stack and report tooling for Level B | UI/E2E implementation and dependencies | Reuse a local deterministic dashboard pattern; real subprocesses only |
| D-04 | Live model provider/runtime and resource limits | Phase 7 feasibility and deterministic gate risk | Local-only approved model; keep deterministic default gate and record resource probes |
| D-05 | Whether to commit result artifacts/media | Repo size vs evidence inspectability | Commit small JSON/screenshots; keep large video/result outputs ignored and reproducible |
| D-06 | Git remote/branch and push timing | GitHub publication state | Initialize/commit locally; add remote/push only if explicitly requested |

## 6. Rollout, rollback, and observability

- **Rollout:** one commit per phase; run `RESULTS_DIR=results/final bash scripts/run_evals.sh` and Markdown/link validation after every phase; optional Level B phases remain behind D-01 and can stop after Phase 4.
- **Rollback:** use Git revert of the phase commit; pack relocation and UI/E2E/model additions are isolated so the deterministic Level A gate remains runnable; docs-only phases have no runtime impact.
- **Observability/evidence:** record exact commands, exit codes, test counts, timings, artifact paths, and observed vs `NOT VERIFIED` status in `docs/evidence.md`, `docs/gate-report.md`, `docs/verification.md`, and `docs/traceability.md`.
- **Stop conditions:** go/no-go before Phases 5–7; stop a phase if its acceptance gate cannot be observed or if a required external dependency/model/hosted run is unavailable and cannot be labelled honestly.

## 7. Required implementation acceptance gates

- [ ] Git baseline exists; clean tree; commit hash recorded.
- [ ] `AGENTS.md` and `CLAUDE.md` exist and links/references valid.
- [ ] Pack/starter layout finalized with no broken links; one clear POC root.
- [ ] `DEMO_MODE` enforced with tests or removed; `TargetOutput` used or removed.
- [ ] `docs/user-journeys/`, `docs/acceptance-criteria/`, `docs/test-matrix/traceability.md` exist with resolving links.
- [ ] README and system architecture expanded with evidence-backed sections and explicit scope decisions.
- [ ] Reusable prompt/plugin/skill assets validated and linked.
- [ ] Evidence retention policy and CI smoke skeleton documented; hosted run observed or marked `NOT VERIFIED`.
- [ ] If Level B: UI/E2E/report and video/GIF outputs verified from actual runs with screenshots/ffprobe evidence.
- [ ] If Level B live model: probes exit 0 with calibration/resource evidence; deterministic gate remains green.
- [ ] Final gate exits `0` with final line `== all demo gates passed ==`; faulted compare exit `1`; reverted compare exit `0`.
- [ ] All docs links/tables/fences validate; unexecuted/hosted items remain `NOT VERIFIED`; commit/push state reported honestly.
