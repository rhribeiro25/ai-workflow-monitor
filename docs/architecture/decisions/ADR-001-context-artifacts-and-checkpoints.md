# ADR-001 — Context, Artifact, and Checkpoint Boundary

| Field | Value |
|---|---|
| Status | Accepted for P0 |
| Date | 2026-12-28 |
| Decision owners | Architecture and Product Owner |
| Accepted | 2026-12-28 |

## Context

The repository has worktree isolation and Markdown handoff/evidence templates, but no runtime context budget, retrieval manifest, artifact schema, checkpoint, or safe-resume implementation. Passing entire conversations between roles would weaken isolation, provenance, and reproducibility.

## Decision

Introduce a logical Context Manager inside the existing orchestration boundary. It will:

- retrieve directly from the authorized worktree and approved external sources;
- scope every request by project, branch, worktree, revision, task, session, and agent run;
- produce retrieval manifests and typed artifact references;
- enforce configurable input/output reserves while representing unavailable provider usage honestly;
- compact completed work into immutable typed checkpoints;
- validate repository state, approvals, and external side effects before resume.

Artifacts use versioned JSON Schema and content digests. Markdown remains a human-readable projection. The Context Manager is a module with ports for sources, token meters, artifact storage, Git state, and clocks; it is not initially a service.

## Consequences

- Agent inputs become smaller, traceable, and role-specific.
- Schema and compatibility governance become mandatory.
- Resume is safer but adds state-machine and idempotency complexity.
- Direct textual retrieval is the first implementation; vector infrastructure remains deferred.

## Rejected alternatives

- **Transfer complete conversations:** excessive context, weak provenance, and cross-role leakage.
- **Create a context microservice now:** operational complexity without measured need.
- **Adopt vector RAG first:** no baseline demonstrates that direct retrieval is insufficient.

## Approval and validation

P0 acceptance requires schema fixtures, path-escape tests, and cross-worktree isolation tests. Checkpoint round trips and failed resume tests belong to P1 and remain implementation-gated even though this ADR defines their boundary.
