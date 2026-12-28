# 06 — Demo Scenarios

| ID | Scenario | Expected highlight |
|---|---|---|
| S1 | Full happy path | Completed, 6-node flow, 5 artifacts, 5 prompt snapshots, all quality passed, `authorize_commit` |
| S2 | Clarification + start gate | Unresolved cards and wrong phrase blocked; exact `确认启动 Super Agent` starts at requirement analysis waiting |
| S3 | Code review rejection | Development and review run twice; decisions `reject,pass`; completed |
| S4 | Integration-test return | Integration test returns upstream to development; attempts/decisions preserved; completed |
| S5 | Verify-only Git path | Completed with `verify_only`; delivery artifact contains it; quality all passed |
| S6 | Spec change approval | No active specs initially; pending change doesn't alter active doc; human acceptance versions and activates it; scope matching works |
| S7 | Product doc protection | Product doc imported active/original; AI rewrite blocked |
| S8 | Artifact diff | Development v1→v2 diff contains feedback and attempt 2 lines |
| S9 | Termination | Current node failed; state terminated; artifacts preserved; files-not-rolled-back warning |
| S10 | Skip code review | Review skipped; remaining workflow completes; quality passed |
| S11 | Workflow asset copy | Built-in read-only; custom copy editable; overwriting built-in blocked |

Fault demo: `missing_test_evidence` causes S1 to fail and quality to report `acceptance:missing_evidence` + `run_evidence:missing_evidence`. Regression compare catches `S1` pass→fail.
