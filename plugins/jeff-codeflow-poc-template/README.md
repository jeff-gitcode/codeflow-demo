# CodeFlow POC Template Plugin

Shareable Claude Code plugin and skill bundle for reusing or adapting this deterministic CodeFlow POC template for another target application, workflow, or POC.

## What is included

| Path | Purpose |
|---|---|
| `skills/jeff-codeflow-poc-template/SKILL.md` | Self-contained adaptation workflow: investigation, linked-spec intake, Level A/B scope, workflow/spec/quality seams, deterministic gate/regression, docs/UJ/AC/test-matrix, optional Level B UI/E2E/video/model layers including full multi-role local live workflow, audit/handoff |
| `skills/jeff-codeflow-poc-template/references/reuse-prompt.md` | Copy-paste prompt for capturing target inputs and deliverables |
| `commands/reuse-poc-template.md` | Slash command that invokes the skill for a target repo/goal |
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
```

## Use as a plain skill

Copy or symlink `skills/jeff-codeflow-poc-template/` into an agent skill directory, for example:

```bash
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.agents/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.copilot/skills/
cp -r plugins/jeff-codeflow-poc-template/skills/jeff-codeflow-poc-template ~/.claude/skills/
```

The skill is self-contained for the adaptation workflow. The source repository provides the working deterministic POC, template pack, prompts, docs, tests, and evidence:

- `template/poc-build-prompt.md`
- `template/rebuild-from-scratch.md`
- `template/template-adoption-guide.md`
- `template/starter/`
- `prompts/reuse-poc-template.md`
- `prompts/generate-system-architecture.md`

## Validate the bundle

If the Claude CLI provides plugin validation, run it from the repository root:

```bash
claude plugin validate .claude-plugin/marketplace.json --strict
claude plugin validate plugins/jeff-codeflow-poc-template --strict
```

If the command is unavailable, validate JSON parsing manually and mark Claude plugin validation as **NOT VERIFIED**.

## Scope and guardrails

This bundle contains instructions and manifests only — it does not install Python dependencies, models, Chromium, ffmpeg, or Allure, and it does not run evaluations by itself. Adaptations must use real target calls in evaluation/E2E paths, synthetic/redacted fixtures, deterministic/offline defaults, explicit human gates where applicable, and honest **NOT VERIFIED** labels for unexecuted or unavailable checks. Level B UI/E2E/video/live-model layers remain optional and require an explicit scope decision; optional full multi-role live execution must keep human gates, decision/fault logic, and the deterministic default unchanged, and cloud/provider execution, provider token/cost accounting, and hosted live runs remain **NOT VERIFIED** unless actually observed.
