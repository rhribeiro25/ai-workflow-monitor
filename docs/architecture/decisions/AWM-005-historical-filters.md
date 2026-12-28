# AWM-005 — Historical execution filters

**Option A approved by the user · OQ-05 · 2026-12-28**

[Card](../../kanban/tasks/AWM-005.md) · [Story](../../stories/product-discovery-input.md) · Specification §25 · STORY-009 · AC-012 · BR-005, BR-006 and BR-018

An owner investigating a failed task should be able to find a particular attempt and inspect its timeline, agents, evidence references and outcome. Return one row per completed execution attempt. A retry is a distinct attempt.

## Priorities

The selected option delivers the Must rows first. The alternative would promote all twelve filters to Must at launch, at the cost of more combinations to validate against the [reference workload](AWM-003-reference-workload.md). Both use the same ordering, empty state and access rules.

| Release priority | Filters | Question answered |
|---|---|---|
| Must | Project, task, workflow execution | Which attempt in this project am I investigating? |
| Must | Execution status, activity type, review severity | Which failed runs involved both a file update and a high-severity finding? |
| Must | Completion date range | Which runs finished during the incident? |
| Should | Branch, worktree, agent | Where did it run and who participated? |
| Could | Workflow stage, error category | Where do similar failures recur? |

## Matching and navigation

- Limit the query to [authorized projects](AWM-001-access-model.md) and [retained history](AWM-002-retention.md) before filtering, counting, suggesting values or paginating. Recheck access and expiry on every page and drill-down. Exclude deleted records immediately.
- Match stable IDs and exact categorical values. Combine different filters with AND and multiple selections within a filter with OR. Match activity and review filters independently within the same attempt. Two matching findings still produce one result. A missing severity cannot satisfy a severity filter.
- Use the completion instant in UTC. Include the start and exclude the end. Reject an empty or reversed interval with a validation message. An omitted bound spans available history on that side.
- Sort by completion time descending, then stable execution ID ascending. Cap each page on the server. Bind the opaque continuation to the caller, scope, query and ordering. Use a consistent snapshot of eligible attempts across pages. Newly completed attempts appear on refresh. Never serve a snapshot through revoked access or after deletion or expiry. Define page limits and cursor representation during STORY-009 refinement.
- Show **No matching executions** for a valid empty search, retain the selections and offer to clear filters. A failed query offers retry. An unauthorized scope receives a generic denial with no names or counts. An invalid or expired continuation requires restarting the search.

## Acceptance examples for AC-012

Use synthetic projects A and B. The owner has access to A only. All dates in the example are within retention unless specified.

| Project | Attempt | Task | Completion UTC | Status | Activity | Review |
|---|---|---|---|---|---|---|
| A | E01 | T1 | 12:00 | FAILED | File update | Two HIGH findings |
| A | E02 | T1 | 12:00 | FAILED | Tool call | None |
| A | E03 | T2 | 12:05 | SUCCEEDED | File update | LOW |
| B | E04 | T1 | 12:06 | FAILED | File update | HIGH |

1. Select A, T1, FAILED, file update and HIGH. Expect E01 once. Opening E01 shows only its authorized evidence. A direct execution filter for E02 returns only E02.
2. Select the interval from 12:00 inclusive to 12:05 exclusive. With a one-row test page, expect E01 then E02. E03 is on the excluded boundary. Inserting a newer completion between requests cannot duplicate E01.
3. Filter A by SUCCEEDED and HIGH. Expect the empty state. Clearing filters shows E03, E01 and E02 in order. E04 contributes no row, count or suggestion.
4. Delete E02 or let it expire before requesting the next page. It must disappear. Revoke A instead and the continuation must disclose nothing.

These examples set product expectations. STORY-009 owns performance measurements and any index selection.
