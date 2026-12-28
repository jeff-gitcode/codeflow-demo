# POC Build Prompt — Single-Entry Builder

Use this file as the single entry prompt when building a POC demo repository from scratch from a linked specification with this template pack.

- **Build contract:** [`rebuild-from-scratch.md`](rebuild-from-scratch.md) — phases, Step 0 intake, repository and data contracts, command manifest, and phase exit gates.
- **Adoption guide:** [`template-adoption-guide.md`](template-adoption-guide.md) — layer selection, adapter seam, checks/calibration, optional evidence layers, audit checklist, and handoff report.
- **Minimal starter skeleton:** [`starter/`](starter/) — runnable deterministic baseline with app, scenarios, adapter, tests, gate, regression compare, CI skeleton, and docs.
- **System architecture prompt:** [`prompts/generate-system-architecture.md`](../prompts/generate-system-architecture.md) — URL-driven prompt that uses `jeff-explore-code-skill` to generate or update `docs/system-architecture.md`.

## How to use

1. Copy the prompt below.
2. Fill every bracketed input.
3. Give it to a coding agent with access to this template pack, the linked specification, and the target repository location.
4. If the agent finds a genuinely blocking ambiguity, answer it before implementation; otherwise require Step 0 artifacts and a plan before code.
5. If you are comparing against a reference repo, use `jeff-explore-code-skill` `/gap` + `/plan` first and record accepted vs implemented scope before coding.

## Required inputs

| Input | Required | Meaning |
|---|---|---|
| Linked specification | yes | URL or path to the source requirements document |
| Target repository | yes | Clean destination path or repository name for the POC |
| Stack constraints | optional | Language, runtime, package manager, conventions, or `choose and record` |
| Evidence scope | optional | `gate only`, `+ real UI/E2E/report`, or `+ walkthrough video/GIF` |
| Allowed dependencies / offline policy | optional | Local-only services/models, no cloud keys, approved libraries |
| Existing code/tests to preserve | only when extending | Paths, commands, or constraints that must not be broken |
| Architecture review URL | optional | URL passed to `jeff-explore-code-skill` to generate `docs/system-architecture.md`; defaults to the linked specification URL |
| Evidence artifact retention | optional | What small results/screenshots/exports to retain; default policy must be recorded in `docs/build-contract.md` |

## Copy-paste prompt

```text
You are building a POC demo repository from scratch using the POC template pack.

PACK FILES TO READ FIRST
- Build contract: template/rebuild-from-scratch.md
- Adoption guide: template/template-adoption-guide.md
- System architecture prompt: prompts/generate-system-architecture.md
- Minimal starter: template/starter/

TARGET INPUTS
- Linked specification: <URL_OR_PATH>
- Target repository: <PATH_OR_REPO_NAME>
- Stack constraints: <language/runtime/package rules, or "choose and record">
- Evidence scope: <gate only | + real UI/E2E/report | + walkthrough video/GIF>
- Allowed dependencies / offline policy: <local-only, no cloud keys, ...>
- Existing code/tests to preserve: <none or paths/commands>
- Architecture review URL: <defaults to linked specification URL>
- Evidence artifact retention: <small results/screenshots in results or assets | docs-only | choose and record>

ORDER OF OPERATIONS
1. Read template/rebuild-from-scratch.md "Build from linked specification" and
   template/template-adoption-guide.md before writing code.
2. Establish repository hygiene before implementation:
   - If the target is not a Git repository, initialize it and make an initial
     baseline commit; record commit hash and clean/dirty state.
   - Create or update AGENTS.md and CLAUDE.md with repository instructions.
   - Keep the template pack outside the generated POC (or under an explicit
     template/ folder if requested). Copy/adapt template/starter/ content into the target
     root; do not leave a nested starter project or pack docs mixed into the POC.
3. Complete Step 0: fetch the linked specification; write
   docs/input-requirements.md, docs/build-contract.md, and docs/traceability.md.
   Label inferred decisions INFERRED. Report blocking questions and stop before
   implementation if any answer changes scope, stack/interface, data rules, or
   acceptance criteria. Record accepted vs out-of-scope layers explicitly.
4. Produce docs/poc-plan.md, docs/current-state-spec.md,
   docs/target-state-spec.md, docs/implementation-prompt.md, and relevant
   framework/probe notes.
5. Follow template/rebuild-from-scratch.md phases 0-8 in order. In Phase 5, generate or
   update docs/system-architecture.md using jeff-explore-code-skill with the
   Architecture review URL as input and prompts/generate-system-architecture.md
   as the output contract. Use template/template-adoption-guide.md to select only layers
   the target supports and to map the adapter, scenarios, checks, and evidence.
6. Copy/adapt the template/starter/ structure into the target root if no existing template
   is provided. Replace the sample domain, fixtures, scenarios, checks, selectors,
   and docs; do not leave sample domain strings behind.
7. Create the dedicated documentation set:
   - docs/user-journeys/UJ-*.md and docs/acceptance-criteria/UJ-*.md for journeys
   - docs/test-matrix/traceability.md mapping requirements/journeys to tests/evidence
   - reusable prompts under prompts/ (and an optional plugin/skill bundle when
     reuse/adoption is in scope)
   - README with architecture diagram, status/verification table, prerequisites,
     quick start, how it works, scenarios, configuration, repository layout,
     limits/risks, explicit omitted/not-applicable layers, reuse/adoption guide,
     evidence, and documentation index
8. Enforce configuration truth: every documented env var/config option must be
   read and enforced or removed; add tests for supported and rejected modes.
9. Record evidence retention: what results/screenshots/exports are retained under
   results/ or assets/ vs generated/ignored; commit small inspectable evidence when
   in scope; do not commit large media unless explicitly requested.
10. Run every applicable phase exit gate and canonical command; record exact
    commands, counts, durations, exit codes, and artifacts.
11. Finish with the audit checklist and handoff report from
    template/template-adoption-guide.md, and report commit/push/hosted status honestly.

REQUIRED COMMAND CONTRACT
- Offline tests: uv run pytest -q (or stack equivalent recorded in docs/build-contract.md)
- Gate: RESULTS_DIR=results/final bash scripts/run_evals.sh (or equivalent)
  - exit 0 only on success
  - final line exactly: == all demo gates passed ==
- Regression compare: exit 1 on regression, exit 0 when no regression
- Target/evaluator probes: exit 0 when applicable checks pass
- Optional UI/E2E/report/video: run and verify only when in scope

REQUIRED REPO AND EVIDENCE CONTRACT
- Git baseline exists; commit hashes recorded at phase checkpoints; final tree clean
  or non-Git state reported honestly.
- AGENTS.md and CLAUDE.md exist; repository structure is clean (no nested starter
  duplicate or pack docs mixed into POC root unless explicitly requested).
- README and docs use evidence-backed claims only; every documented config option
  is implemented and tested or removed.
- Dedicated user-journey, acceptance-criteria, and test-matrix docs exist when
  journeys exist, or their omission is explicitly recorded.
- Reusable adoption prompt(s) and optional plugin/skill bundle exist when reuse
  is in scope.
- Evidence retention policy is recorded; small inspectable artifacts retained in
  scope; unretained outputs marked generated/ignored.
- CI workflow includes offline tests + probe/target job; add smoke/model job when
  applicable; hosted execution is NOT VERIFIED until actually observed.

RULES
- No fabricated pass counts, scores, thresholds, screenshots, reports, CI runs,
  or hosted status.
- Mark unexecuted, unavailable, hosted-only, or inferred items NOT VERIFIED.
- Synthetic/redacted fixtures only; no secrets, tokens, real PII, or private URLs.
- Real target calls only in evaluation/E2E paths; do not mock target outputs in
  gated tests.
- Preserve existing code/tests and repository conventions; ask one concise
  question only for genuinely blocking ambiguity.
- Document accepted scope gaps explicitly instead of leaving them implicit.
- Report exact results, evidence paths, commit/push state, and remaining
  limitations.
```

## Completion checklist

- [ ] Git baseline/commit exists and working tree state is clean or reported honestly; `AGENTS.md` and `CLAUDE.md` exist.
- [ ] Template pack and `template/starter/` are placed outside the POC root or under an explicit `template/` folder; no nested duplicate project; all links resolve.
- [ ] `docs/input-requirements.md`, `docs/build-contract.md`, and `docs/traceability.md` exist and every in-scope requirement maps to scenarios, tests, and evidence.
- [ ] `docs/system-architecture.md` exists when architecture documentation is in scope; it was generated or updated with `jeff-explore-code-skill` from the supplied URL, cites file/section evidence, includes Mermaid diagrams, and marks gaps **NOT VERIFIED**.
- [ ] Dedicated `docs/user-journeys/`, `docs/acceptance-criteria/`, and `docs/test-matrix/traceability.md` exist for journeys, or omission is explicitly recorded.
- [ ] Every documented configuration/env option is read and enforced or removed, with tests for supported/rejected modes.
- [ ] Evidence retention policy is recorded; small in-scope results/screenshots/exports are retained under `results/` or `assets/`.
- [ ] Reusable prompt(s), and optional plugin/skill bundle, exist and are linked from README when reuse is in scope.
- [ ] Applicable layers are implemented; omitted layers have a recorded not-applicable rationale.
- [ ] Offline tests and applicable probes exit `0`.
- [ ] One-command gate exits `0` with the exact final marker `== all demo gates passed ==`.
- [ ] Regression compare exits `1` on the injected fault and `0` when reverted.
- [ ] Optional UI/E2E/report/video layers ran and were verified only if in scope; otherwise marked not applicable.
- [ ] README and docs include architecture/status/quick start/limits/reuse/evidence with observed results; scope boundaries are explicit.
- [ ] CI includes offline tests + probe and applicable smoke job; hosted execution observed or marked **NOT VERIFIED**.
- [ ] Working tree, commit, push, and hosted-run status are reported honestly.
