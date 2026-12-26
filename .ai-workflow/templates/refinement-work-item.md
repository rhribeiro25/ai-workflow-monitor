# Refinement Work Item

| Field | Value |
|---|---|
| Work item ID | `<allocate with: python3 .ai-workflow/scripts/kanban.py allocate ...>` |
| Task type | `<DECISION, IMPLEMENTATION, SPIKE, or REFINEMENT>` |
| Outcome | `<one observable outcome>` |
| Owner | `<agent or role>` |
| AI execution budget | `<= 60 minutes` |
| Dependencies | `<IDs or none>` |
| Parallelization | `<safe group or sequential reason>` |
| Worktree | `<dedicated worktree/branch requirement>` |
| Kanban card | `docs/kanban/tasks/<AWM-NNN>.md` |

## Requirement traceability

- Business rule: `<BR-ID>`
- Acceptance criterion: `<AC-ID>`
- Refinement decision/ADR: `<ID or none>`

## File or component scope

- Owned paths/components: `<explicit scope>`
- Excluded paths/components: `<explicit exclusions>`

## Technology and architecture constraints

- Selected technology: `<technology and pinned/managed version source>`
- Architecture boundary: `<bounded context, module, port, or adapter>`
- Dependency direction: `<allowed dependencies>`

## Design-pattern decision

- Pattern: `<pattern or none>`
- Demonstrated force: `<problem being solved>`
- Placement and participants: `<where and how>`
- Trade-off and simpler alternative: `<why this choice is proportional>`

## TDD plan

### RED

- First failing test or deterministic validation: `<test name and expected failure>`
- Command: `<focused command>`

### GREEN

- Minimum behavior: `<smallest behavior that makes RED pass>`

### REFACTOR

- Expected structural improvement: `<naming, cohesion, duplication, boundary>`

## Validation commands

```bash
<focused test command>
<applicable regression/gate command>
```

## Acceptance criteria

- [ ] `<observable and testable result>`

## Definition of Done

- [ ] RED evidence captured for the expected reason.
- [ ] GREEN and REFACTOR validations pass.
- [ ] Applicable deterministic gates pass.
- [ ] Documentation and traceability are updated.
- [ ] No unresolved blocker remains inside this work item.

## Risks, assumptions, and approvals

- Risks: `<risk or none>`
- Assumptions: `<assumption or none>`
- Required approval: `<approval ID or none>`

## Sizing check

- Expected AI execution budget: `<15–60 minutes>`
- Why it fits: `<bounded behavior, known files, known test command>`
- Split/spike trigger: `<condition requiring a new work item>`
