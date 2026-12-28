# Product Owner acceptance — AWM-003

| Field | Value |
|---|---|
| Task | [AWM-003](../../../kanban/tasks/AWM-003.md) · DECISION |
| Workflow execution | `decisions-20261228T182108Z` |
| Product Owner execution | `po_decisions/AWM-003` |
| Decision | **APPROVED** |
| Decided at | 2026-12-28T18:29:35Z |

## Objective and scope

Define repeatable local performance acceptance for Codex monitoring. This assessment covers the [reference workload decision](../../../architecture/decisions/AWM-003-reference-workload.md) and its traceability to the [catalog](../../../kanban/product-discovery-input-tasks.md), [story](../../../stories/product-discovery-input.md) and [technical dossier](../../../kanban/product-discovery-input.md).

**OQ-04 · PD-04** — Use 3 concurrent executions, 5 subscribers and 100,000 historical events. Submit 1–16 KiB events at 10/s with a 30-second burst at 50/s on 4 CPUs and 8 GiB RAM.

## Acceptance scenarios

The Product Owner inspected the documented behavior for SM-01 through SM-05, NFR-01 through NFR-03. All results below refer to the decision record.

| Scenario | Expected | Observed in the decision | Result |
|---|---|---|---|
| Reproduce the fixture | Specify load, environment, seed and subscriber scope. | The procedure fixes the CPU and memory budget, event mix, 100,000-event seed, three active executions and five subscribers. | PASS |
| Recalculate continuous delivery | Count the burst once and retain the full denominator. | 570 × 10 + 30 × 50 yields 7,200 events. Each subscriber needs 6,840 timely observations. The correlation threshold is 7,128 events. | PASS |
| Expire the live cursor | Keep authorized history recoverable without exposing revoked or deleted data. | The fixture covers a two-day gap with a one-day test cursor and explicit negative cases. | PASS |

## Engineering evidence and reviews

[Checks and review evidence](../../AWM-001/decisions-20261228T182108Z/gate-result.md) for `ffbb1fa7` links the human decision to the published records. The catalog searches, whitespace and workflow checks passed, including 39 workflow tests. Aria approved quality, Yuki approved architecture and Sofia approved security with zero remaining findings.

The separate application check failed its single context test due to the missing R2DBC URL tracked by [AWM-008](../../../kanban/tasks/AWM-008.md). This decision changes no executable code, API contract or migration. No runtime, coverage or release approval is implied.

## Decision and limitations

Independent arithmetic confirmed the fixture totals, latency and correlation thresholds and the 100 missed events in the short outage. Performance remains unmeasured. OQ-07 determines the live resume window and expiry experience.
