# Workflow Execution Plan

| Field | Value |
|---|---|
| Workflow execution ID | `<workflow-execution-id>` |
| Trigger/request ID | `<request-id>` |
| Task IDs | `<task-ids>` |
| Flow | `create_story`, `refine` or `implement` |
| Base revision | `<git-revision>` |
| Manager execution ID | `<agent-execution-id>` |
| Created at | `<RFC-3339>` |

## Outcome and approved scope

`<business outcome, scope, and exclusions>`

## Entry conditions

| Condition | Evidence | Status |
|---|---|---|
| Approved story | `<artifact reference>` | `PASS | BLOCKED` |
| Technical refinement | `<artifact reference>` | `PASS | NOT_APPLICABLE | BLOCKED` |
| Required approvals available | `<approval references>` | `PASS | BLOCKED` |

## Work items

| Work item | Owner | Dependencies | Files/components | Branch/worktree | Exit criteria |
|---|---|---|---|---|---|
| `<id>` | `<agent>` | `<ids>` | `<owned paths>` | `<branch and path>` | `<criteria>` |

## Model selection for delegated stages

| Task or request | Stage | Role and skill | Workload and reason | Requested model and effort | Observed model and effort | Fallback or constraint |
|---|---|---|---|---|---|---|
| `<id>` | `<stage>` | `<assignment>` | `<class and short reason>` | `<pair or inherit>` | `<reported pair or UNAVAILABLE>` | `<reason or none>` |

## Parallel groups and integration order

`<bounded parallel work, conflicts, capacity, and merge/integration order>`

## Resource allocation

| Resource | Allocation |
|---|---|
| Ports | `<unique ports>` |
| Containers | `<unique names>` |
| Database/schema | `<isolated allocation>` |
| Build/temp paths | `<isolated paths>` |

## Gates, reviews, and acceptance

`<applicable deterministic gates, Aria/Yuki/Sofia reviews, and Product Owner acceptance plan>`

## Risks, blockers, and approvals

`<known risks, unresolved decisions, human approvals, and stop conditions>`

