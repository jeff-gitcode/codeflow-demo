# CodeFlow POC Template Plugin

Shareable Claude Code plugin and skill bundle for reusing or adapting this deterministic CodeFlow POC template for another target application, workflow, or POC.

## Quick start — install and build a new POC

**Claude Code** (one-time install, then one command per new folder):
```bash
claude plugin marketplace add /path/to/codeflow-demo
claude plugin install jeff-codeflow-poc-template@codeflow-demo
```
```text
/build-poc-from-scratch <linked spec URL/path, D:/dev/my-poc, stack constraints, Level A gate only>
```

**omp** (skills only; no slash commands — invoke `skill://jeff-poc-from-scratch` with the same four inputs):
```bash
cp -r /path/to/codeflow-demo/plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch ~/.agents/skills/
cp -r /path/to/codeflow-demo/plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.agents/skills/
```

Intake fields: `prompts/reuse-poc-template.md` or `template/poc-build-prompt.md`. Default scope is Level A (`== all demo gates passed ==`); Level B layers require explicit approval. Slash commands need an authenticated Claude Code REPL (`/login` first; **NOT VERIFIED** in headless `-p` mode).

## What is included

| Path | Purpose |
|---|---|
| `skills/jeff-codeflow-poc-template/SKILL.md` | Reuse/adaptation workflow: investigation, linked-spec intake, Level A/B scope, workflow/spec/quality seams, deterministic gate/regression, docs/UJ/AC/test-matrix, optional Level B UI/E2E/video/model layers including full multi-role local live workflow, audit/handoff |
| `skills/jeff-poc-from-scratch/SKILL.md` | From-scratch POC builder skill: linked-spec intake, repo hygiene, Step 0, phases 0–8, deterministic gate, optional evidence/live/Promptfoo layers, publication |
| `skills/jeff-poc-from-scratch/assets/` | Bundled template pack (`template/`), six-prompt reusable set (`prompts/`), and `pack-manifest.json` synced from the source repository for standalone skill use |
| `skills/jeff-codeflow-poc-template/references/reuse-prompt.md` | Copy-paste prompt for capturing target inputs and deliverables |
| `commands/reuse-poc-template.md` | Slash command that invokes the reuse/adaptation skill for a target repo/goal |
| `commands/build-poc-from-scratch.md` | Slash command that invokes the from-scratch builder skill for a linked spec/target repo |
| `.claude-plugin/plugin.json` | Plugin metadata |

## Install as a Claude Code plugin

From a local checkout of this repository (marketplace manifest is `.claude-plugin/marketplace.json`):

```text
/plugin marketplace add /path/to/codeflow-demo
/plugin install jeff-codeflow-poc-template@codeflow-demo
```

After restarting/continuing the Claude Code session, invoke the skill or command:

```text
/jeff-codeflow-poc-template
/reuse-poc-template <target repo/path, entry point, evidence scope>
/jeff-poc-from-scratch
/build-poc-from-scratch <linked spec URL/path, target repo, stack, evidence scope>
```

## Use as a plain skill

Copy or symlink either or both skill directories into an agent skill directory, for example:

```bash
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch ~/.agents/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.agents/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch ~/.copilot/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.copilot/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-poc-from-scratch ~/.claude/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.claude/skills/
```

**In omp:** copy the two skill directories into `~/.agents/skills/` (same `name`/`description` frontmatter as native omp skills); omp resolves them as `skill://jeff-poc-from-scratch` and `skill://jeff-codeflow-poc-template`. Slash commands and `prompts/*.md` are plain text prompts in omp — invoke them by asking for the named workflow and passing the intake fields from `prompts/reuse-poc-template.md` or `template/poc-build-prompt.md`. Observed earlier: both skills copied from the installed Claude plugin cache and resolved via `skill://` in omp; the from-scratch bundle has since expanded to 53 files (template pack + six prompts + manifest).

Both skills are self-contained for their workflows. The from-scratch skill bundles a synced copy of the template pack and all six reusable prompts under `skills/jeff-poc-from-scratch/assets/`, plus `pack-manifest.json` for freshness/provenance checks; the source repository remains the canonical source for the working deterministic POC, template pack, prompts, docs, tests, and evidence. After changing `template/` or any file under `prompts/`, run `uv run python scripts/sync_plugin_template.py` to refresh the bundle:

- `template/poc-build-prompt.md`
- `template/rebuild-from-scratch.md`
- `template/template-adoption-guide.md`
- `template/starter/`
- `prompts/generate-system-architecture.md`
- `prompts/generate-docs.md`
- `prompts/generate-user-journey-e2e-plan.md`
- `prompts/implement-user-journey-e2e-playwright.md`
- `prompts/record-user-journey-video-evidence.md`
- `prompts/reuse-poc-template.md`
- generated `assets/pack-manifest.json`

## Validate the bundle

If the Claude CLI provides plugin validation, run it from the repository root:

```bash
uv run python scripts/sync_plugin_template.py --check
claude plugin validate .claude-plugin/marketplace.json
claude plugin validate plugins/jeff-codeflow-poc-template
```

Observed local validation (Claude Code `2.1.116`):
- `uv run python scripts/sync_plugin_template.py --check` → bundled assets in sync.
- Bundled starter dry-run → `23 passed`, probe `3/3`, gate exit `0`.
- `skill-creator` `quick_validate.py` → valid for both skills.
- `claude plugin validate .claude-plugin/marketplace.json` → validation passed (`metadata.description` required; root `$schema`/`description` keys are rejected by this CLI).
- `claude plugin validate plugins/jeff-codeflow-poc-template` → validation passed.
- `--strict` is not accepted by Claude Code `2.1.116` (`error: unknown option '--strict'`).

If the command is unavailable, validate JSON parsing manually and mark Claude plugin validation as **NOT VERIFIED**.

Observed local install on Claude Code `2.1.116` (CLI equivalent of `/plugin marketplace add` + `/plugin install`):
```bash
claude plugin marketplace add /path/to/codeflow-demo
claude plugin install jeff-codeflow-poc-template@codeflow-demo
claude plugin list
```
Historical observed install: `jeff-codeflow-poc-template@codeflow-demo` `0.1.0` enabled at user scope with 55 bundled files under `~/.claude/plugins/cache/codeflow-demo/jeff-codeflow-poc-template/0.1.0`; the current source manifest is `0.1.1` with the expanded prompt bundle and `pack-manifest.json`. After upstream skill edits, a directory-marketplace install keeps the old cached files even when `claude plugin install` reports the version already latest; refresh with `claude plugin uninstall jeff-codeflow-poc-template@codeflow-demo` followed by `claude plugin install jeff-codeflow-poc-template@codeflow-demo`. Slash-command invocation inside a live Claude Code REPL is **NOT VERIFIED**: `claude -p` rejects slash commands even for built-ins (`/help`, `/model` → "isn't available in this environment"), and `/init` reports `Not logged in · Please run /login`, so an authenticated interactive REPL is required.


### 2026-12-31 validation (v0.1.1 prompt bundle)

- Validation baseline commit: `3528d5f` (bundle assets from `3c84260`).
- `claude --version` → `2.1.332 (Claude Code)`.
- `claude plugin validate .claude-plugin/marketplace.json` → `Validation passed`.
- `claude plugin validate plugins/jeff-codeflow-poc-template` → `Validation passed`.
- `uv run python scripts/sync_plugin_template.py --check` → `bundled assets are in sync (45 template files + 6 prompts; digest f716dd202cd8)`.
- Hosted CI run `52958559825` on `3528d5f` → `success`; `offline` (including `Validate bundled pack sync`) and `deterministic-gate` passed; `live-smoke` skipped because it is manual-dispatch only.
- Installed `jeff-codeflow-poc-template@codeflow-demo` version `0.1.1`, user scope, enabled, read from the source directory; `/home/jeffl/.agents/skills/jeff-poc-from-scratch` symlinked to the canonical 53-file pack with six prompts and digest `f716dd202cd8`.

Current HEAD after the Windows `git -C` note: `sync_plugin_template.py --check` → `bundled assets are in sync (45 template files + 6 prompts; digest 00355b16fe43)`; the `3528d5f` digest and install values above are historical evidence.

## Scope and guardrails

This bundle contains instructions and manifests only — it does not install Python dependencies, models, Chromium, ffmpeg, or Allure, and it does not run evaluations by itself. Adaptations must use real target calls in evaluation/E2E paths, synthetic/redacted fixtures, deterministic/offline defaults, explicit human gates where applicable, and honest **NOT VERIFIED** labels for unexecuted or unavailable checks. Level B UI/E2E/video/live-model layers remain optional and require an explicit scope decision; optional full multi-role live execution must keep human gates, decision/fault logic, and the deterministic default unchanged, and cloud/provider execution, provider token/cost accounting, and hosted live runs remain **NOT VERIFIED** unless actually observed.
