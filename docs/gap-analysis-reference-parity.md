# Reference-Parity Gap Analysis — CodeFlow POC vs deepeval-demo

- **Date:** 2026-12-28
- **Method:** `jeff-explore-code-skill` gap analysis — static source/doc inspection, symbol/test counts, Git metadata, Orca tab resolution, and the current POC's recorded local verification evidence.
- **Baseline note:** findings below describe the pre-Phase-1 baseline; Phase 0 Git baseline and Phase 1 pack/DEMO_MODE/TargetOutput/retention changes are tracked in `docs/implementation-plan.md` and `docs/evidence.md`.
- **Current repo:** `/mnt/d/dev/codeflow-demo` (not a Git repository).
- **Reference repo:** `/mnt/d/dev/deepeval-demo` (Orca tab `70250177-c38d-4433-9fa0-920960f40918` resolved to `D:\dev\deepeval-demo`; Git branch `master`, HEAD `1973bd7`, 31 commits, clean vs `origin/master`, remote `https://github.com/jeff-gitcode/deepeval-demo.git`).
- **Current verification evidence (recorded earlier):** 58 tests passed; 11/11 scenarios; target probe 3/3; gate exit 0 with `== all demo gates passed ==`; faulted regression compare exit 1; reverted compare exit 0 (`docs/evidence.md`).
- **Reference verification evidence:** taken from the reference repository's recorded README status table (`/mnt/d/dev/deepeval-demo/README.md:32-47`) and docs; its tests/gate were not rerun during this review.

## 1. Current state

The current repo is a scoped deterministic POC of the linked CodeFlow article:

- **Implemented:** five roles + built-in workflow assets (`data/roles.json`, `data/workflow_general_ai_team.json`), clarification cards/requirement card (`src/codeflow_poc/clarifications.py`), specification library with human approval/scope/product protection (`src/codeflow_poc/specs.py`), workflow engine with human gates/rework/upstream returns/Git authorization/skip/terminate (`src/codeflow_poc/engine.py`), quality coverage/metrics/artifact diff (`src/codeflow_poc/quality.py`), scenarios S1–S11 (`evals/`), 45 unit/API tests (`tests/`), probe/gate/regression scripts (`scripts/`), docs 01–11, evidence/gate/verification/traceability/system-architecture, and template pack assets (`rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, `prompts/generate-system-architecture.md`, `starter/`).
- **Observed strengths:** strictly local deterministic runtime; 58 observed passing tests; 11/11 deterministic scenarios; explicit failure-path tests; 726-line system architecture with Parts I–IV; evidence docs with exact commands; honest `NOT VERIFIED` boundaries; fast gate (`58 passed in 1.15s` gate step).
- **Scope boundary:** no UI, no browser E2E, no Allure/video/GIF, no real model runtime or token accounting, no real file edits/Git commits; these are documented as out of scope in `docs/build-contract.md` and `docs/input-requirements.md`.

## 2. Future/target state

Two target levels are possible; the plan should decide between them before implementation:

| Level | Target | Includes |
|---|---|---|
| **A — Accepted gate-only POC (baseline)** | Keep deterministic CLI/API scope; close repo hygiene, docs structure, reusable-asset, CI and evidence-maintenance gaps | Git baseline, AGENTS/CLAUDE, clean pack layout, dedicated UJ/AC/test-matrix docs, prompt/plugin/skill assets, retained evidence policy, CI smoke skeleton, README/architecture depth |
| **B — Reference parity** | Also build the evidence and evaluation layers present in `deepeval-demo` | Level A plus real UI/dashboard, Playwright E2E, Allure report/screenshots/traces, journey video/GIF, model-backed path/probes and layered evaluation suites where applicable |

**Recommendation:** complete Level A first (it closes durable engineering/documentation gaps and keeps the fast local gate), then decide Level B explicitly via an RFC/scope decision rather than drifting into partial UI/model work.

## 3. Gap inventory

| ID | Priority | Gap | Current evidence | Reference evidence | Disposition |
|---|---|---|---|---|---|
| G-01 | P0 | No Git repository, commit baseline, branch, remote, or history | `git status` → `fatal: not a git repository`; top-level has no `.git` | `git status` clean on `master...origin/master`; 31 commits; HEAD `1973bd7`; remote `origin` | **Implement** — initialize and commit baseline before changes |
| G-02 | P0 | Missing repository assistant instructions | No `AGENTS.md` / `CLAUDE.md` at current root | `/mnt/d/dev/deepeval-demo/AGENTS.md`, `CLAUDE.md` present (1,347 bytes each) | **Implement** |
| G-03 | P0 | Template pack and starter mixed into POC root | Top-level includes `rebuild-from-scratch.md`, `template-adoption-guide.md`, `poc-build-prompt.md`, `prompts/`, `starter/` beside POC package | Reference keeps rebuild/adoption guides under `docs/` (`docs/rebuild-from-scratch.md`, `docs/template-adoption-guide.md`), prompts under `prompts/`, and has no nested starter project | **Implement** — move pack to `template/` or remove from POC repo; update links |
| G-04 | P0/P1 | `DEMO_MODE` documented but not enforced | `README.md:114`, `src/codeflow_poc/config.py:23`, `scripts/run_evals.sh:9`, `tests/test_config.py:10-25`; no `DEMO_MODE`/`Settings.mode` usage in `src/codeflow_poc/engine.py` | Reference documents deterministic vs live modes and exercises live/script behavior (`README.md:68-98`, `README.md:337-354`) | **Implement** — enforce/reject non-deterministic mode or remove setting |
| G-05 | P1 | No dedicated user-journey, acceptance-criteria, or test-matrix docs; docs tree is flat | `docs/` = 27 files / 1,266 lines, no subdirectories (`docs/system-architecture.md` has internal Part III journeys only) | `docs/` = 37 files / 5,119 lines; subdirs `docs/user-journeys/` (5 UJ files), `docs/acceptance-criteria/` (5 files), `docs/test-matrix/traceability.md`; plus `docs/user-journey-e2e-plan.md`, `docs/user-journey-video-evidence.md` | **Implement** — add UJ/AC/test-matrix docs even for gate-only scope |
| G-06 | P1 | README lacks reference-level depth and several structural sections | `README.md` 157 lines; headings at `:31` status, `:48` prereqs, `:58` quick start, `:87` how it works, `:150` docs index; no reuse section, no UI/E2E/GIF/CI sections, no detailed config/runtime limits sections | Reference `README.md` 614 lines; sections include template reuse (`:101`), local judges/model choice (`:337`), Web UI (`:355`), Real E2E/Allure (`:376`), GIF (`:430`), one-command gate/CI (`:463`), limits (`:549`), docs index (`:573`) | **Implement** — expand structure/reuse/limits; mark UI/E2E/model sections as out of scope if Level A |
| G-07 | P2 | System architecture document is materially shorter/less detailed | `docs/system-architecture.md` 726 lines | `docs/system-architecture.md` 1,751 lines; more detailed module/algorithm/data-contract/verification sections | **Implement** — deepen per-file algorithms, contracts, verification coverage, change recipes and journey details |
| G-08 | P1 | Reusable adoption assets are thin: no plugin/skill bundle and only one prompt in `prompts/` | `prompts/` has only `generate-system-architecture.md` | `prompts/` has 6 prompt files (docs/system docs/E2E plan/Playwright/video/reuse); `.claude-plugin/marketplace.json`; `plugins/jeff-deepeval-eval-template/` (README, plugin.json, commands, LICENSE, icon) | **Implement** — add reusable POC prompts and package skill/plugin assets |
| G-09 | P1 (Level B) | No real UI/dashboard | No `ui/` directory | `ui/app.py` 474 lines: Streamlit Journey Verification Dashboard with real buttons/tabs/evidence views | **Decision** — implement only if Level B parity selected |
| G-10 | P1 (Level B) | No browser E2E/Playwright layer | No `tests/e2e/` directory | `tests/e2e/conftest.py` 89 lines + 4 journey files (66/61/72/56 lines) | **Decision** — implement only if Level B selected |
| G-11 | P1 (Level B) | No Allure report, screenshots, or trace evidence | No Allure helpers/report/screenshots/none under `assets/` | `src/deepeval_demo/allure_evidence.py`, `evidence_tools.py`; `assets/screenshots/` 3 PNGs + placeholder; report steps in README `:376-429` | **Decision** — implement with UI/E2E layer |
| G-12 | P1 (Level B) | No walkthrough video/GIF pipeline or published media | No video scripts; no `assets/` directory; `results/` only `.gitkeep` | `scripts/journey_evidence_video.py` 347 lines; `src/deepeval_demo/journey_video.py`; `assets/journey-evidence-video.gif` 16,870,442 bytes; README GIF section `:430-462` | **Decision** — implement last if video evidence required |
| G-13 | P1 (Level B) | No live model/evaluator layers or probes | `eval` layers are deterministic scenarios only; `scripts/` has `probe_target.py`, no judge/app model probes; no `judge.py`/`rubrics.py`/`retrieval.py`/live agent path | `scripts/probe_judge.py`, `scripts/probe_app_model.py`; `src/deepeval_demo/{agent,judge,rubrics,custom_metrics,retrieval}.py`; README status rows `:32-47` show offline 56 + e2e 18 + trajectory 10 + component 2 + conversational 1 + smoke 1 + 4 browser E2E | **Decision** — accepted out-of-scope for deterministic POC unless Level B model parity is explicitly approved |
| G-14 | P2 | Test breadth is smaller | 48 test functions across 10 files; 58 collected/observed; 3,007 Python lines in POC scope | 89 test functions across 17 files (incl. 4 browser journeys); 6,305 Python lines | **Implement partially** — add config/DEMO_MODE/docs-validation tests; add E2E tests only with Level B |
| G-15 | P1 | No retained result artifacts or visual evidence under repo | `results/` contains only `.gitkeep`; no `assets/` | `results/` 532 files; `assets/` 5 files (GIF + screenshots) | **Decision/Implement** — document retention policy; retain small selected evidence exports/screenshots |
| G-16 | P1 | CI lacks a smoke/live job skeleton | `.github/workflows/ci.yml` only offline tests + target probe | `.github/workflows/deepeval.yml` has offline-and-smoke job incl. Ollama install/pull + smoke eval | **Implement skeleton** — add smoke job; keep hosted execution **NOT VERIFIED** until run |
| G-17 | P2 | Unused generic target-output contract | `src/codeflow_poc/run_context.py:9` defines `TargetOutput`; no source references found outside this module | Reference uses its equivalent contracts throughout (`AgentOutput`, `RunRecord`, etc.) | **Implement or remove** — wire it into app contract or delete dead code |

## 4. Risks and impacts

| Gap group | Risk if unchanged | Mitigation |
|---|---|---|
| G-01/G-02/G-03 | No safe rollback/review baseline; ambiguous repo layout; broken links when moving pack | Git baseline first; move pack in isolated commit; validate all links; add `AGENTS.md`/`CLAUDE.md` |
| G-04 | Users expect `DEMO_MODE` control but setting is ignored | Enforce deterministic-only validation or remove env/config/docs references; add tests |
| G-05/G-06/G-07 | Onboarding/review difficulty; requirements not linked to dedicated journeys/acceptance docs | Add UJ/AC/test-matrix docs; expand README/system architecture using observed evidence |
| G-08 | Weak reuse/adoption path; users cannot reuse POC template easily | Add prompt set + plugin/skill package + usage docs; validate manifests/links |
| G-09/G-10/G-11/G-12 | Demo credibility/evidence gap if parity expected; reviewer cannot inspect UI/visual evidence | Scope decision first; implement UI→E2E→report→video in phases with real commands only |
| G-13 | No evidence of real model behavior/calibration; cannot compare live evaluation layers | Explicitly accept deterministic-only scope or run a separate model-backed RFC/phase with local model calibration |
| G-14/G-16 | Regression/CI coverage gap; untested config path | Add tests and smoke workflow skeleton; record hosted status honestly |
| G-15/G-17 | Result evidence not inspectable; dead contract confusion | Document/retain selected artifacts; remove or use `TargetOutput` |

## 5. Recommended migration sequence

1. Create Git baseline and record the Level A/B decision.
2. Add `AGENTS.md`/`CLAUDE.md`; move template pack/starter out of POC root and validate links.
3. Enforce or remove `DEMO_MODE`; resolve unused `TargetOutput`.
4. Add dedicated UJ/AC/test-matrix docs and expand README/system architecture.
5. Add reusable prompt/plugin/skill assets and update reuse docs.
6. Decide/retain result evidence; add CI smoke skeleton; expand tests.
7. If Level B: implement UI + Playwright E2E + Allure/screenshots, then video/GIF, then live model/eval layers in separate gated phases.
8. Refresh architecture/evidence/traceability and rerun full gate.

## 6. Open decisions

| ID | Decision | Options | Recommendation |
|---|---|---|---|
| D-01 | Target level | A: accepted gate-only; B: reference parity | Start with A; decide B after A is clean |
| D-02 | Pack relocation | Move to `template/` inside repo; move to separate repo; keep but document | Move to `template/` (or separate pack repo) and update links |
| D-03 | UI/E2E stack if Level B | Reuse local dashboard style (e.g. Streamlit) + Playwright + Allure | Only after D-01; use real controls/subprocesses, no mocks |
| D-04 | Live model layer if Level B | Local Ollama only; provider APIs; defer | Local-only model with probes; keep deterministic gate default |
| D-05 | Evidence artifact retention | Commit small JSON/screenshots; commit all media; docs-only | Commit small deterministic exports/screenshots; do not commit giant video unless requested |
| D-06 | Git remote/branch | Local only; add origin and push | Init/commit locally first; push only when explicitly requested |

## 7. Required evidence to close gaps

| Gap IDs | Required closure evidence |
|---|---|
| G-01/G-02/G-03 | `git rev-parse HEAD`, `git status --short --branch`, remote URL (if any), new `AGENTS.md`/`CLAUDE.md`, link validation result, final repo tree |
| G-04 | Tests showing deterministic mode accepted and unsupported mode rejected, or docs/config diff removing the setting |
| G-05/G-06/G-07 | UJ/AC/test-matrix files with resolving links; README/system-architecture diff; Markdown link/table/fence validation output; UJ→test→evidence mapping |
| G-08 | `prompts/*.md` and plugin/skill bundle files; manifest JSON validation; README links; no unresolved placeholders |
| G-09/G-10/G-11 | `ui/app.py`; Playwright execution output (`4 passed` or actual observed result); report screenshots/trace verification; Allure report result |
| G-12 | ffprobe/manifest/caption/GIF checks with actual duration/resolution/frame/audio observations; README embed/regeneration instructions; unrerun paths marked `NOT VERIFIED` |
| G-13 | Probe command outputs (exit 0), calibration/repeatability notes, environment/resource measurements; if deferred, explicit scope decision in `docs/build-contract.md` |
| G-14/G-16 | `uv run pytest -q` actual count/output; gate output; workflow YAML syntax check; hosted CI result or `NOT VERIFIED` |
| G-15/G-17 | Retained `results/`/`assets/` files or documented retention decision; `TargetOutput` usage or removal diff |
| All | Final `RESULTS_DIR=results/final bash scripts/run_evals.sh` output ending `== all demo gates passed ==`; regression faulted exit 1/reverted exit 0; clean tree/commit state |

## 8. Evidence limits and unknowns

- Current repo is not a Git repository, so current history/blame/PR/ownership evidence is unavailable.
- CodeGraph/GitNexus was not available; this review used targeted `rg`, direct file reads, local inventories, test counts, and Orca terminal metadata.
- Reference tests/gate were not rerun; reference suite outcomes are quoted from its recorded README status (`/mnt/d/dev/deepeval-demo/README.md:32-47`).
- The reference README line count and docs counts reflect the local checkout at commit `1973bd7`; GitHub may differ if the remote moved.
- Gap priority and Level A/B recommendation are assessment/judgment, not observed runtime facts.
