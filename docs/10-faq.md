# 10 — FAQ

**Is this a full CodeFlow clone?** No. It is a scoped deterministic POC of the human-gated workflow, specs, and evidence concepts.

**Does it call real models?** No. Role execution is labeled `deterministic-simulator`; token usage is `not_measured`.

**Does it modify files or run Git commits?** No. File edits and Git operations are out of scope; only the Git authorization decision is modeled and recorded.

**Why is there no UI/E2E/video?** Evidence scope is gate only; the article's desktop/H5 UI is out of scope for this POC. The training docs and architecture describe what a later UI layer could add.

**How are specs made active?** `propose_change` creates a pending suggestion; only a named human reviewer via `accept_change` changes content/version/status. Empty default specs are not loaded.

**What happens when a review/test fails?** Review rejection automatically returns to development with feedback and preserved attempts. Integration-test waiting can call `return_upstream("development", feedback)`. Attempts and artifact versions remain queryable.

**What does regression compare catch?** Pass-to-fail transitions, missing candidate scenarios, and score drops beyond tolerance (`0.05` default).
