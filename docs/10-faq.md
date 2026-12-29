# 10 — FAQ

**Is this a full CodeFlow clone?** No. It is a scoped deterministic POC of the human-gated workflow, specs, and evidence concepts.

**Does it call real models?** The default deterministic role execution is labeled `deterministic-simulator` and token usage is `not_measured`. The optional local live layer calls Ollama `llama3.2:3b` for role reports, including a full five-role workflow via `WorkflowSession(execution_mode="live")`, and `qwen2.5:7b` for a calibrated binary judge; cloud providers/provider token accounting remain out of scope / NOT VERIFIED.

**Does it modify files or run Git commits?** No. File edits and Git operations are out of scope; only the Git authorization decision is modeled and recorded.

**How is Promptfoo used?** Optional local eval `evals/promptfoo/` wraps the real live role-report path in a Python provider and checks five role reports with 25 shared/role assertions; observed `5 passed (100%)`, 0 failures/errors, plus calibration `1 passed / 4 failed` (expected known-bad). It requires a separately installed Promptfoo CLI and is not part of the deterministic gate.

**Why is there no UI/E2E/video?** Level B Phase 5 added a real Streamlit dashboard, 4 Playwright browser journeys, and Allure report/screenshot/trace evidence; Phase 6 added a narrated/subtitled walkthrough video and GIF; Phase 7 added optional local Ollama probe/judge tests and a full five-role live workflow (`scripts/run_live_workflow.py`). Desktop/H5/shared-workspace UI remains out of scope.

**How are specs made active?** `propose_change` creates a pending suggestion; only a named human reviewer via `accept_change` changes content/version/status. Empty default specs are not loaded.

**What happens when a review/test fails?** Review rejection automatically returns to development with feedback and preserved attempts. Integration-test waiting can call `return_upstream("development", feedback)`. Attempts and artifact versions remain queryable.

**What does regression compare catch?** Pass-to-fail transitions, missing candidate scenarios, and score drops beyond tolerance (`0.05` default).
