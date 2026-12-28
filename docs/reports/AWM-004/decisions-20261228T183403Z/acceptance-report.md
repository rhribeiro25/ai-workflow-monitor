# Product Owner acceptance — AWM-004

| Field | Value |
|---|---|
| Task | [AWM-004](../../../kanban/tasks/AWM-004.md) · DECISION |
| Workflow execution | `decisions-20261228T183403Z` |
| Product Owner execution | `po456/AWM-004` |
| Decision | **APPROVED** |
| Decided at | 2026-12-28T18:40:22Z |

## Objective and scope

Preserve enough evidence to investigate Codex activity without exposing confidential material. This assessment covers the [sensitive data and fixtures decision](../../../architecture/decisions/AWM-004-sensitive-data.md) and its traceability to the [catalog](../../../kanban/product-discovery-input-tasks.md), [story](../../../stories/product-discovery-input.md) and [technical dossier](../../../kanban/product-discovery-input.md).

**OQ-06 · PD-06** — Accept only validated metadata. Drop unknown fields, omit unsafe optional fields and reject unsafe required fields or sanitizer failures. No synthetic secret may leak.

## Acceptance scenarios

The Product Owner inspected the documented behavior for BR-014 through BR-017, AC-006, AC-011 and SM-06. All results below refer to the decision record.

| Scenario | Expected | Observed in the decision | Result |
|---|---|---|---|
| Classify allowed data | Keep validated facts and exclude confidential or unknown content. | The field table separates scoped identifiers, bounded facts, confidential material and excluded content. | PASS |
| Submit unsafe input | Omit unsafe optional values and reject unsafe required fields or sanitizer failure. | F02–F07 specify safe removal or rejection before logging, spooling or publishing. F08 covers scope denial and F10 covers replay and export. | PASS |
| Protect safe values | Catch over-filtering and prevent disclosure across sinks. | F01 and F09 distinguish zero from missing data. Release checks require zero disclosures and inspection of all outputs. | PASS |

## Engineering evidence and reviews

[Checks and review evidence](gate-result.md) for `13665112` links the human decision to the published records. The catalog searches, whitespace and workflow checks passed, including 39 workflow tests. Aria approved quality, Yuki approved architecture and Sofia approved security with zero remaining findings.

The separate application check failed its single context test due to the missing R2DBC URL tracked by [AWM-008](../../../kanban/tasks/AWM-008.md). This decision changes no executable code, API contract or migration. No runtime, coverage or release approval is implied.

## Decision and limitations

The approved decision preserves safe metadata while excluding unsafe content. Security approved the policy and F01–F10, including handling of false positives and revocation. Runtime sanitization, library selection and automated execution of the synthetic cases remain future work.
