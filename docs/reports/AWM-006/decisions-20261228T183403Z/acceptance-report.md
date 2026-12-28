# Product Owner acceptance — AWM-006

| Field | Value |
|---|---|
| Task | [AWM-006](../../../kanban/tasks/AWM-006.md) · DECISION |
| Workflow execution | `decisions-20261228T183403Z` |
| Product Owner execution | `po456/AWM-006` |
| Decision | **APPROVED** |
| Decided at | 2026-12-28T18:40:55Z |

## Objective and scope

Restore a consistent execution view after live delivery is interrupted. This assessment covers the [reconnect recovery decision](../../../architecture/decisions/AWM-006-reconnect-recovery.md) and its traceability to the [catalog](../../../kanban/product-discovery-input-tasks.md), [story](../../../stories/product-discovery-input.md) and [technical dossier](../../../kanban/product-discovery-input.md).

**OQ-07 · PD-07** — Resume live delivery for 15 minutes. Replay in order without visible duplicates. After expiry or overflow, show catch-up from authorized, retained history.

## Acceptance scenarios

The Product Owner inspected the documented behavior for STORY-004, AC-005, SM-02 and SM-04. All results below refer to the decision record.

| Scenario | Expected | Observed in the decision | Result |
|---|---|---|---|
| Resume at the boundary | Allow replay up to and including 15 minutes. | The updated benchmark switches to history one millisecond after the limit. Ten seconds of baseline traffic yields 100 missed events. | PASS |
| Interrupt delivery or overflow a queue | Avoid gaps and duplicate visible events. | The client advances only after applying a contiguous prefix. Overflow triggers visible, bounded historical catch-up. | PASS |
| Expire or revoke access | Preserve recoverable history and protect restricted records. | The two-day case recovers retained events. Revocation and deletion cases disclose no protected records. | PASS |

## Engineering evidence and reviews

[Checks and review evidence](../../AWM-004/decisions-20261228T183403Z/gate-result.md) for `13665112` links the human decision to the published records. The catalog searches, whitespace and workflow checks passed, including 39 workflow tests. Aria approved quality, Yuki approved architecture and Sofia approved security with zero remaining findings.

The separate application check failed its single context test due to the missing R2DBC URL tracked by [AWM-008](../../../kanban/tasks/AWM-008.md). This decision changes no executable code, API contract or migration. No runtime, coverage or release approval is implied.

## Decision and limitations

The 15-minute boundary, replay ordering and fallback states agree with the approved decision and preserve recovery of retained, authorized events. STORY-004 still owns protocol selection and checkpoint encoding. No runtime benchmark was run.
