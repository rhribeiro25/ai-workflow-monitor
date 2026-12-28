# Agentic Engineering Evolution — Planning Input

| Field | Value |
|---|---|
| Source | `/home/rhribeiro_25/Documents/agentic-engineering-improvements.md` |
| Imported | 2026-12-28 |
| Status | P0 approved on 2026-12-28; later phases require separate approval |
| Applies to | Repository workflow, agents, skills, contracts, monitoring integration, and documentation |

## Objective

Evolve the repository into a reliable, context-aware, measurable multi-agent software-engineering system while preserving its hybrid orchestration, deterministic controls, worktree isolation, and monitoring boundary.

## Required planning outcome

Before application implementation begins, the repository must contain an evidence-based:

- current-state assessment;
- requirement-by-requirement gap analysis;
- dependency map and prioritized backlog;
- architecture evolution and proposed decision records;
- context, handoff, checkpoint, memory, and skill lifecycle contracts;
- test and evaluation strategy;
- migration, rollback, security, and observability plan;
- list of decisions requiring human approval.

Application code, infrastructure, and executable implementation tasks are outside this planning change. Proposed decisions remain non-binding until approved.

## Required capabilities

1. Preserve hybrid orchestration and deterministic execution where rules are known.
2. Retrieve minimal, revision-scoped context from the authorized worktree and treat retrieved content as untrusted data.
3. Introduce a logical Context Manager with budgets, compaction, typed checkpoints, safe resume, and explicit identity.
4. Transfer typed, validated artifacts instead of whole conversations.
5. Define working, episodic, semantic, and procedural memory with provenance, retention, conflict, and approval rules.
6. Treat skills as versioned, testable components with independent evaluation and controlled release.
7. Preserve one worktree per modifying task and the repository's existing maximum of three concurrent tasks.
8. Enforce deterministic quality gates, least privilege, redaction, path safety, bounded retries, and human approvals.
9. Keep monitoring decoupled through versioned events and APIs without introducing a broker without evidence.
10. Deliver incrementally, starting with isolation, direct retrieval, structured handoffs, and one evaluated skill.

## Repository conventions that take precedence

- Commands remain `create story for "docs/specification/<file-name>.md"`, `refine "docs/stories/<file-name>.md"`, and comma-separated `implement AWM-NNN` identifiers.
- Refinement outputs remain under `docs/kanban/`; `docs/refinement/` is not used.
- Concurrent implementation remains capped at three until measurements support an approved change.
- All documentation is written in English.
- Proposed executable tasks receive sequential `AWM-NNN` identifiers only after the plan is approved and refinement allocates them.

## Approval boundary

Explicit human approval is required before application code is changed, a new runtime or infrastructure dependency is introduced, persistent memory is enabled, or any proposed architecture decision becomes accepted.
