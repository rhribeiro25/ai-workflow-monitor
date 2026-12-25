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

- Build a dependency graph and choose hierarchical, sequential, parallel, handoff, or deterministic execution per stage.
- Run at most three task executions concurrently. Parallel writes require separate branches, worktrees, ownership, and resources.
- Keep the main context focused on requirements, decisions, dependencies, and final synthesis. Delegate only bounded independent work.
- Route specialist findings directly to the responsible owner; involve the manager only for coordination, conflict, exhausted retries, or escalation.
- Stop after ten automated correction attempts and request human direction.
- Never replace tool evidence with an agent assertion.
- Require Aria quality review, Yuki architecture review, Sofia security review, then independent Product Owner acceptance before completion.
- Preserve IDs, artifacts, findings, gate results, handoffs, and acceptance evidence for monitoring and traceability.

