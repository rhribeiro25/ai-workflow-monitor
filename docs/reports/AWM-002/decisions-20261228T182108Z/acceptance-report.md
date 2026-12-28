# Product Owner acceptance — AWM-002

| Field | Value |
|---|---|
| Task | [AWM-002](../../../kanban/tasks/AWM-002.md) · DECISION |
| Workflow execution | `decisions-20261228T182108Z` |
| Product Owner execution | `po_decisions/AWM-002` |
| Decision | **APPROVED** |
| Decided at | 2026-12-28T18:29:34Z |

## Objective and scope

Bound how long local monitoring data remains available and how it can leave the system. This assessment covers the [retention and deletion decision](../../../architecture/decisions/AWM-002-retention.md) and its traceability to the [catalog](../../../kanban/product-discovery-input-tasks.md), [story](../../../stories/product-discovery-input.md) and [technical dossier](../../../kanban/product-discovery-input.md).

**OQ-03 · PD-03** — Keep completed history for 30 days and minimal audit records for 90 days. Limit spooling to 24 hours, sanitize exports, confirm deletion and provide no managed backups.

## Acceptance scenarios

The Product Owner inspected the documented behavior for BR-018, AC-005, AC-012, NFR-04. All results below refer to the decision record.

| Scenario | Expected | Observed in the decision | Result |
|---|---|---|---|
| Review retention by category | Document owner, duration, export, deletion and audit handling. | The inventory covers seven categories. The policy separates 30-day history, 90-day minimal audit and the 24-hour spool cap. | PASS |
| Delete history or request an export | Restrict both operations to the authorized owner. | The checks require confirmation, preserve minimal audit data, reject producers and block exports when sanitization fails. | PASS |
| Restore an external copy | Account for deleted or expired history. | No managed backups are provided. The proposal keeps unreconciled copies offline. | PASS |

## Engineering evidence and reviews

[Checks and review evidence](../../AWM-001/decisions-20261228T182108Z/gate-result.md) for `ffbb1fa7` links the human decision to the published records. The catalog searches, whitespace and workflow checks passed, including 39 workflow tests. Aria approved quality, Yuki approved architecture and Sofia approved security with zero remaining findings.

The separate application check failed its single context test due to the missing R2DBC URL tracked by [AWM-008](../../../kanban/tasks/AWM-008.md). This decision changes no executable code, API contract or migration. No runtime, coverage or release approval is implied.

## Decision and limitations

The seven categories account for lifecycle ownership, retention and audit handling. The controls restrict export and deletion as approved. Cleanup scheduling, clock definitions and export format are refinement proposals. DEC-010 remains open for evidence outside the collector.
