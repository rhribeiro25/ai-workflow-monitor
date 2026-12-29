---
name: technical-refinement
description: Refine a story under docs/stories into a technical dossier, dependency graph and one-hour AWM cards. Use before implementation or to update a stale refinement.
---

# Technical refinement

The governed trigger is `refine "docs/stories/<file-name>.md"`. Validate the story path, preserve its basename, save the technical dossier as `docs/kanban/<file-name>.md`, and publish the task/dependency catalog as `docs/kanban/<file-name>-tasks.md`. Never create `docs/refinement/`.

Read the approved story and relevant architecture decisions before proposing implementation.

Start with the acceptance examples and inspect the smallest relevant path through code, tests and build configuration. Reconcile the task registry, catalog and cards before allocation. Reuse an existing task for the same outcome, preserve its history and flag conflicting ownership. A repeat refinement of unchanged inputs must allocate no new IDs.

- Identify affected components, dependency direction, data changes, external contracts, compatibility, security/privacy, performance, observability, and operational impact.
- Inspect the repository's current stack, build, code, tests, and approved decisions before selecting technology. Prefer an existing supported technology unless a documented requirement exposes a concrete gap.
- Select the technologies needed by the story. For every addition, replacement, or upgrade, document decision drivers, compatibility, license/cost, security, operations, testability, at least one viable alternative, the rejected option, and the evidence supporting the choice. Verify current versions and compatibility from authoritative sources when the repository does not already pin them.
- Select a proportional architecture: bounded contexts, module boundaries, dependency direction, ports/adapters, data ownership, concurrency model, integration style, and enforceable architecture rules. Route material decisions to `$architecture-governance` and an ADR.
- Select design patterns only for demonstrated forces. For each chosen pattern, state the problem, participants, placement, trade-offs, and simpler rejected alternative. Record `none` when no pattern is justified; never add a pattern to satisfy a checklist.
- Define implementation slices, ownership, worktree isolation, sequencing, integration order, and rollback or recovery behavior.
- Specify unit, integration, architecture, contract, and end-to-end testing responsibilities.
- For each changed trust boundary, identify the input, authority check, failure behavior and negative test. For a hot path, name the bounded resource and how to measure it. Keep unmeasured performance expectations explicit.
- Mark API impact and route applicable work through `$contract-first-openapi` before implementation.
- Record assumptions and decisions that require human approval.
- Save the specification under `docs/kanban/` and maintain traceability to story rules and acceptance criteria.
- Do not implement production behavior during refinement.
- Write the dossier, catalog, task cards, ADRs, and contracts in English and pass the documentation-language gate.

## One-hour AI work-item policy

Break every implementation slice into independently assignable work items with an AI execution budget of at most `60` minutes in the reference repository environment. The budget is a sizing guardrail, not a guaranteed wall-clock completion time.

When an existing decision or refinement proceeds to implementation, keep its ID, catalog entry, decisions and evidence. Use `.ai-workflow/scripts/kanban.py promote` for the completed documentation phase and recheck readiness. Keep the approved decision as a prerequisite within the card and avoid self-dependencies. Use `.ai-workflow/scripts/kanban.py allocate` only for distinct new outcomes. Never issue another ID just to implement or document the same task.

Every work item must contain:

- stable ID and one observable outcome;
- requirement and acceptance-criterion traceability;
- dependencies and safe parallelization status;
- responsible agent/role and file or component ownership;
- applicable technology, architecture, and design-pattern constraints;
- the first failing TDD test or deterministic RED validation;
- exact focused test and gate commands;
- testable acceptance criteria and Definition of Done;
- AI execution budget in minutes, no greater than `60`;
- risks, assumptions, and required approvals.

Keep RED, GREEN, and REFACTOR for one behavior in the same work item. Do not create separate implementation and after-the-fact test tasks. A work item must not combine unrelated components, multiple external contracts, or more than one uncertain technical problem.

If the work cannot credibly fit within `60` minutes, split it by behavior, boundary, contract, migration step, or testable vertical outcome. If sizing remains uncertain, create a read-only or disposable technical spike of at most `60` minutes whose output is evidence and a revised decomposition. Mark refinement `BLOCKED` when an oversized or uncertain item cannot be safely split.

Use `.ai-workflow/templates/refinement-work-item.md` for each work item. A refinement is not implementation-ready until all work items satisfy the policy and their dependency graph has no unresolved cycle.

Publish the story-level task catalog to `docs/kanban/<file-name>-tasks.md`, every refined work item to `docs/kanban/tasks/`, and rebuild `docs/kanban/board.md`. New tasks begin in `BACKLOG` and move to `READY` only when their Definition of Ready and dependencies are satisfied.

Cross-check IDs, budgets, prerequisites and owners against the cards. Identify shared build files and other write conflicts before promising parallel execution. Return the first eligible group, pending decisions and verification commands. Distinguish a proposed future command from a gate already available in the checkout.

If refinement exposes a question requiring human judgment, do not infer an answer. Record it with `kanban.py ask`, block only the affected task, and ask immediately in the active session. When the human answers, update the authoritative refinement and every affected story, ADR, contract, or policy before recording the answer with `kanban.py answer`. Revalidate those documents before continuing.

