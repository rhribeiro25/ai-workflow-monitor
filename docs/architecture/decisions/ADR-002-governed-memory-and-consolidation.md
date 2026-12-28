# ADR-002 — Governed Memory and Consolidation

| Field | Value |
|---|---|
| Status | Proposed — blocked by retention decision DEC-010 |
| Date | 2026-12-28 |
| Decision owners | Product, Architecture, and Security |

## Context

The repository has procedural memory in versioned skills, agents, templates, and workflow configuration. It has no governed episodic or semantic memory. Persisting agent output without provenance and lifecycle controls could retain secrets, malicious instructions, stale decisions, or contradictions.

## Proposed decision

Use four explicit scopes:

- working memory exists only for an agent run;
- episodic memory contains validated session checkpoints and outcomes;
- semantic memory contains approved, evidence-backed project lessons;
- procedural memory remains version-controlled skills, templates, workflow rules, and conventions.

Episodic memory may be introduced only after checkpoint safety passes. Semantic memory and consolidation remain disabled until retention, access, deletion, conflict, expiration, and revalidation rules are approved. Consolidation produces candidate lessons asynchronously; it never publishes rules automatically. Consequential changes require human approval and repository review.

Use existing storage mechanisms first. PostgreSQL/JSONB is a candidate only when runtime persistence is required. `pgvector` and RAG require a measured retrieval benefit and a separate approval.

## Consequences

- Provenance and lifecycle are part of every durable memory record.
- Memory can improve reuse without silently changing agent policy.
- Human review limits speed but prevents untrusted automatic promotion.
- Retention and deletion become product and security requirements, not implementation details.

## Rejected alternatives

- **Persist all conversations:** violates minimization and increases sensitive-data risk.
- **Automatically convert outcomes to skills:** permits poisoned or incorrect rules to become procedural authority.
- **Adopt vector storage immediately:** adds cost and threat surface before direct retrieval is evaluated.

## Approval and validation

Required evidence includes redaction, access, deletion, expiry, conflict, revocation, poisoned-input, and cross-project isolation tests. No implementation may proceed while DEC-010 is unresolved.
