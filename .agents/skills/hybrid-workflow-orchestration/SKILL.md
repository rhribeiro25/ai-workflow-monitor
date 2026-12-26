---
name: hybrid-workflow-orchestration
description: Orchestrate this repository's create-story, refine, and implement workflows using dependency-aware stages, bounded parallelism, direct handoffs, deterministic gates, independent reviews, and Product Owner acceptance.
---

# Hybrid workflow orchestration

Read `docs/architecture/hybrid-multi-agent-workflow.md` before planning a complete workflow.

Before executing a project workflow:

1. Read `.ai-workflow/workflow.toml` and select the flow named by the trigger.
2. Run `python3 .ai-workflow/scripts/validate_workflow.py`; stop as `BLOCKED` if it fails.
3. Execute stages only when their dependencies are satisfied. Record a conditionally skipped stage as `NOT_APPLICABLE` with its evaluated reason.
4. Use the contracts in `.ai-workflow/templates/` for plans, handoffs, findings, gate results, and acceptance reports.
5. Treat any mandatory gate whose configured command is unavailable as `BLOCKED`, never as skipped or passed.

## Trigger contracts

- `create story for "docs/specification/<file-name>.md"` reads the specification and writes `docs/stories/<file-name>.md` with the same basename.
- `refine "docs/stories/<file-name>.md"` writes the technical dossier to `docs/kanban/<file-name>.md` and its required task catalog to `docs/kanban/<file-name>-tasks.md`. No `docs/refinement/` directory is used.
- `implement <trigram-id>, <trigram-id> [, <trigram-id>...]` accepts one to three comma-separated task IDs. A trigram ID is `AWM-NNN`; resolve each card before modifying the project.
- Reject malformed paths, basename drift, malformed ID lists, missing source artifacts, unknown cards, duplicates, and attempts to implement blocked or non-READY tasks.
- Write every artifact under `docs/` in English and run `python3 .ai-workflow/scripts/validate_docs.py`; non-English content blocks the flow until translated.
- When the syntax is valid but required business or technical information is missing, record a structured question against the affected story/task, ask the human immediately, update the source and derived documents after the answer, and resume only after validation. Do not invent the missing information.

- Build a dependency graph and choose hierarchical, sequential, parallel, handoff, or deterministic execution per stage.
- For every `refine` flow, require technology selection, a proportional architecture blueprint, justified design-pattern decisions, and a dependency graph of work items individually budgeted at no more than 60 minutes of AI execution. Oversized items are split or the flow is `BLOCKED`; uncertain items become timeboxed spikes or block.
- Reject a refinement work item that omits its outcome, traceability, dependencies, owner, scope, technical constraints, RED test, validation commands, acceptance criteria, Definition of Done, time budget, or risks.
- Run at most three task executions concurrently. Parallel writes require separate branches, worktrees, ownership, and resources.
- Before implementation, run `python3 .ai-workflow/scripts/worktree.py allocate <AWM-NNN...> --now <ISO-8601-UTC>`. The deterministic preflight must confirm an `IMPLEMENTATION` or `SPIKE` type, a clean base worktree, READY/unblocked cards, unique IDs, unused branches/paths, and total active implementation worktrees no greater than three.
- Use exactly one task per `task/AWM-NNN` branch and sibling `../ai-workflow-monitor-awm-nnn` worktree. Allocation records both values on the card and moves it to `IN_PROGRESS`; never implement in the base worktree.
- Run `python3 .ai-workflow/scripts/worktree.py validate` as a mandatory gate. Do not create a fourth implementation worktree; wait until an existing task is integrated or explicitly abandoned and cleaned up.
- Keep the main context focused on requirements, decisions, dependencies, and final synthesis. Delegate only bounded independent work.
- Route specialist findings directly to the responsible owner; involve the manager only for coordination, conflict, exhausted retries, or escalation.
- Stop after ten automated correction attempts and request human direction.
- Never replace tool evidence with an agent assertion.
- Require Aria quality review, Yuki architecture review, Sofia security review, then independent Product Owner acceptance before completion.
- Preserve IDs, artifacts, findings, gate results, handoffs, and acceptance evidence for monitoring and traceability.

## Human questions and Kanban control

- Allocate every work item through `python3 .ai-workflow/scripts/kanban.py allocate`; only the serialized allocator may issue repository-global `AWM-NNN` IDs. Never invent, reuse, or renumber task IDs.
- Publish each allocated task as a card under `docs/kanban/tasks/` and keep its state, ownership, blocker, timestamps, transitions, decisions, branch, and worktree current. Respect the WIP and transition policies in `.ai-workflow/workflow.toml`.
- When a product, business, architecture, security, privacy, scope, or risk decision needs a human answer, pause only the affected task branch and use `kanban.py ask` to record the question, context, options/trade-offs, recommendation, affected documents, owner, and blocking reason.
- Ask the human immediately while the Codex session is active. If no session is active, the repository cannot initiate contact: persist the blocker and ask it first when the workflow resumes. Never treat silence or elapsed time as approval.
- After receiving an answer, first update all affected authoritative stories, refinements, ADRs, contracts, or policies. Then use `kanban.py answer` to record the answer and updated document paths, revalidate the changed documents, clear the blocker, and resume the branch.
- Move cards as stage evidence is produced: `BACKLOG -> READY -> IN_PROGRESS -> VALIDATION -> REVIEW -> ACCEPTANCE -> DONE`. `BLOCKED` is a flag, not a column; `DONE` requires explicit Definition of Done confirmation.

