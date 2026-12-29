# AWM-008 — Database-independent application context

| Field | Value |
|---|---|
| Request | `context-20261229T152218Z` · implement AWM-008 |
| Coordinator | workflow_manager · intake008 · 2026-12-29T15:22:18Z |
| Intake revision | `8f1663b` |
| Scope | [Card](../../../kanban/tasks/AWM-008.md) · [Acceptance criteria](../../../kanban/product-discovery-input-tasks.md#awm-008--make-the-application-context-test-database-independent) · [STORY-011](../../../stories/agentic-engineering-improvements.md) |

Use the released AWM-006 slot for `task/AWM-008` in `../ai-workflow-monitor-awm-008`. The user approved priority over AWM-004 and requested reusable worktree slots. Keep workflow administration separate from the test-only candidate. No dependency, production setting, schema, API or domain rule changes are authorized.

The existing full-context test supplies RED. Confirm the R2DBC URL failure before the Kotlin test owner introduces test-local connection setup. Retain the real application, reactive web infrastructure and Spring Data wiring. Verify the focused test, full suite, assembly and check with no developer database, using the existing wrapper and isolated build under `.kotlin/awm-008`. AWM-009 owns actual PostgreSQL connectivity.

The manager intake handoff used `workflow_manager` and `hybrid-workflow-orchestration` for standard test configuration work. Requested `gpt-6.2-sol:medium`, observed pair unavailable. Checkers validate without editing. Run mandatory gates before independent Aria, Yuki and Sofia reviews and Product Owner acceptance. The missing coverage, static analysis and security tasks present a foundation ordering issue.
