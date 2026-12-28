# Story — Evidence-Based Agentic Engineering Evolution

| Field | Value |
|---|---|
| Epic ID | EPIC-002 |
| P0 stories | STORY-011 through STORY-014 |
| Source | `docs/specification/agentic-engineering-improvements.md` |
| Status | P0 APPROVED — P1 THROUGH P3 REQUIRE SEPARATE APPROVAL |
| Priority | High |
| Owner | Product Owner |
| Implementation authorization | P0 only, granted by the Product Owner on 2026-12-28 |

## Product outcome

As an engineering team using Codex, we want isolated, context-aware, observable agent workflows whose outputs and decisions can be validated and resumed, so that parallel software delivery remains trustworthy as the number of tasks, projects, agents, and skills grows.

## Value hypothesis

Explicit context identity, typed artifacts, deterministic checks, and evaluated skills will reduce cross-task leakage and unverifiable agent claims before the platform invests in persistent memory or semantic retrieval.

## Scope

### Included

- repository audit and measurable baseline;
- direct, revision-scoped context retrieval;
- context budgets and typed checkpoints;
- validated handoff and artifact contracts;
- safe resume and failure isolation;
- skill authoring, evaluation, release, and regression policy;
- memory lifecycle design with deferred persistence;
- context, skill, memory, and quality event contracts;
- incremental rollout, migration, rollback, and human approvals.

### Excluded from the first milestone

- vector search or a RAG service;
- autonomous promotion of learned rules;
- a message broker or new microservice;
- storage migration;
- raw prompt, response, hidden reasoning, credential, or unrestricted tool-output collection;
- increasing concurrency above three;
- application implementation before plan approval.

## Delivery slices

| Product ID | Outcome | Depends on | Authorization |
|---|---|---|---|
| STORY-011 — Green deterministic baseline | Current application and workflow checks are intentionally configured and reproducible. | None | Approved P0 |
| STORY-012 — Execution identity and artifact contracts | Machine-readable schemas and runtime validation establish trusted exchanges. | STORY-011, ADR-001 | Approved P0 |
| STORY-013 — Worktree-scoped direct retrieval | Agents retrieve bounded, revision-aware context from their authorized worktree. | STORY-012 | Approved P0 |
| STORY-014 — Validated structured handoffs | Producers and consumers exchange typed artifacts and reject invalid scope, provenance, or revision. | STORY-012, STORY-013 | Approved P0 |
| Proposed P1 — Evaluated skills and checkpoint recovery | One skill is evaluated and execution state can compact and resume safely. | P0 acceptance | Not authorized |
| Proposed P2 — Governed episodic memory | Session records honor approved retention, deletion, access, and provenance. | P1, DEC-010 | Not authorized |
| Proposed P3 — Semantic retrieval and consolidation evaluation | Semantic memory is adopted only when evidence shows a benefit. | P2 | Not authorized |

## Acceptance criteria

1. Every capability in the source specification is classified as implemented, partial, missing, or deferred with repository evidence.
2. Every runtime artifact carries project, branch, worktree, revision, task, session, and agent-run identity where applicable.
3. A consumer rejects an artifact with an invalid schema, unauthorized path, incompatible revision, or unverifiable provenance.
4. Direct retrieval searches the assigned worktree first, returns source and freshness metadata, and does not treat retrieved text as instructions.
5. Checkpoint compaction preserves goals, acceptance criteria, security constraints, decisions, evidence references, pending work, and side-effect state.
6. Resume fails closed when the repository revision, worktree identity, checkpoint schema, or external side-effect assumptions do not validate.
7. Independent task failure does not cancel unrelated task executions.
8. A pilot skill is compared with a baseline on normal, negative, ambiguous, adversarial, tool-failure, and isolation cases using deterministic assertions where possible.
9. Persistent project memory cannot be written without evidence, provenance, redaction, retention classification, conflict handling, and required approval.
10. Monitoring uses versioned, idempotent, redacted events and represents unavailable metrics as unavailable rather than zero.
11. Existing commands, three-task concurrency, AWM numbering, worktree rules, and English documentation remain compatible.
12. No application implementation begins until the Product Owner approves the plan and all blocking decisions for the selected milestone are resolved.

## Success measures

Initial thresholds must be established from a representative baseline rather than invented. The baseline must measure:

- cross-task or cross-worktree isolation failures;
- artifact validation pass and rejection reasons;
- task success, retry, recovery, and human-intervention rates;
- context input, output, cached-token, and compaction data when the provider exposes them;
- retrieval relevance and hit rate using an explicitly defined denominator;
- skill activation precision and recall plus outcome quality by skill version;
- quality-gate and architecture-regression rates.

## Definition of Ready for implementation

- this story and the technical plan are explicitly approved;
- proposed ADRs required by the selected milestone are accepted;
- retention and access decisions required by the selected slice are decided; persistent memory remains blocked by DEC-010;
- the pilot skill and representative evaluation corpus are selected before P1, not P0;
- executable work is refined into sequential `AWM-NNN` cards of at most 60 minutes each;
- affected contracts have owners and compatibility rules;
- mandatory deterministic gates for the slice are executable.

## Definition of Done

Done is evaluated per approved epic. It requires passing deterministic gates, independent Aria/Yuki/Sofia reviews, traceable evidence, updated architecture and contracts, rollback evidence, and independent Product Owner acceptance.

## Product Owner decision log

| Date | Decision | Scope |
|---|---|---|
| 2026-12-28 | Approved the recommended defaults and authorized P0 refinement and task creation. | EPIC-002; STORY-011 through STORY-014; ADR-001; JSON Schema 2020-12; direct retrieval; three-worktree limit; no P0 persistent memory or RAG. |
