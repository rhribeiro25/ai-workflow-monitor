# AWM-005 — Historical query execution plan

| Field | Value |
|---|---|
| Execution and request | `history-20261229T103826Z` · implement AWM-005 |
| Coordinator | workflow_manager · intake005 · 2026-12-29T10:38:26Z |
| Intake revision | `34645ac` |
| Scope | [Card and approvals](../../../kanban/tasks/AWM-005.md) · [Dossier §30](../../../kanban/product-discovery-input.md#30-standalone-historical-execution-queries) · [Tests and gates](../../../kanban/product-discovery-input-tasks.md#awm-005--filter-and-page-historical-executions) |

The approved AC-012 slice covers seven filters, ordering and stable in-memory pagination over sanitized attempts. OQ-05 and the existing access and retention decisions supply the rules. No wider story approval is implied. Discovery, business rules, technical refinement and architecture are unchanged. The owner approved freeing the AWM-003 checkout for this execution under SLOT-005. AWM-004 remains queued.

Use `task/AWM-005` in `../ai-workflow-monitor-awm-005`. The unit test owner starts with `HistoryQueryPolicyTest.matchesCombinedFiltersOnce`. The Kotlin owner implements `query/domain/HistoryQueryPolicy.kt` after RED, then refactors under regression tests. No other branch is merged. Build in the dedicated checkout under `.kotlin/awm-005` using the existing wrapper, build configuration and linked source tree to isolate tracked build outputs. No database, ports or containers are required for focused tests.

Route the plan, tests and Kotlin stages as sensitive because revoked access and evicted history must remain private. The manager handoff used `workflow_manager` and `hybrid-workflow-orchestration` with `gpt-6.3-astra:high` requested and observed pair unavailable. Checkers run deterministic commands.

Verify that new completions cannot shift pages and that a saved position confers no authority. OpenAPI, integration tests, migration and new architecture-rule tests are not applicable because this slice adds only a domain rule. The existing domain architecture gate applies. Run all required gates before parallel Aria, Yuki and Sofia reviews and independent Product Owner acceptance. AWM-008 and the unavailable foundation checks may block review.

## Execution record

The manager allocated the worktree at `54edfef` and synchronized the assignment record at `e52dbae`. Unit-test handoff `red005` used `unit_test_engineer` and `test-engineering` with `gpt-6.3-astra:high` requested and observed pair unavailable. The coordinator ran the focused commands and handled Kotlin GREEN, extra regression cases and refactoring in the existing context with `kotlin-tdd-implementation`. Gate execution used `deterministic-quality-gates` directly. See the [candidate results](gate-result.md).
