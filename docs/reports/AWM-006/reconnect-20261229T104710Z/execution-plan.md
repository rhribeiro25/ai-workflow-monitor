# AWM-006 — Reconnect recovery execution plan

| Field | Value |
|---|---|
| Request | `reconnect-20261229T104710Z` · implement AWM-006 |
| Coordinator | workflow_manager · intake006 · 2026-12-29T10:47:10Z |
| Intake revision | `a5d8f5d` |
| Scope | [Approvals](../../../kanban/tasks/AWM-006.md) · [Dossier §31](../../../kanban/product-discovery-input.md#31-standalone-reconnect-recovery) · [Cases and commands](../../../kanban/product-discovery-input-tasks.md#awm-006--recover-missed-events) |

The approved AC-005 slice uses existing product and business decisions. The owner authorized an isolated Kotlin policy and release of the AWM-005 checkout. Allocate `task/AWM-006` in `../ai-workflow-monitor-awm-006` ahead of AWM-004. Preserve the AWM-005 branch and evidence. No other branch is merged.

Start with the exact-limit RED test, implement eligibility and then exercise replay, recovery, authorization and progress before refactoring. Run Gradle in `.kotlin/awm-006` with the local wrapper, unchanged build scripts and linked sources to isolate tracked build outputs. No database, ports or containers are assigned.

Sensitive routing applies because replay must protect inaccessible history. Intake used workflow_manager with hybrid-workflow-orchestration and refinement used technical_refiner with technical-refinement. Both requested `gpt-6.3-astra:high` with observed pairs unavailable. Use deterministic tools for validation.

No new HTTP, integration, architecture-rule or migration contract applies to this domain policy. Domain architecture checks remain mandatory. Run applicable gates before parallel Aria, Yuki and Sofia reviews and independent Product Owner acceptance. The application context and missing checks are known validation risks.

## Execution record

The manager allocated the worktree at `00450e8` and synchronized the assignment record at `b4b242c`. Test handoff `red006` used `unit_test_engineer` and `test-engineering` for the eligibility cases with `gpt-6.3-astra:high` requested and observed pair unavailable. The coordinator ran the focused commands and handled replay tests, Kotlin GREEN and refactoring in the existing context with `kotlin-tdd-implementation`. Gate execution used `deterministic-quality-gates` directly. See the [candidate results](gate-result.md).
