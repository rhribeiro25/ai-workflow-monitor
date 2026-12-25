---
name: technical-refinement
description: Refine an approved story into an implementation-ready technical specification covering dependencies, boundaries, data, contracts, security, performance, testing, migration, risks, and delivery slices.
---

# Technical refinement

Read the approved story and relevant architecture decisions before proposing implementation.

- Identify affected components, dependency direction, data changes, external contracts, compatibility, security/privacy, performance, observability, and operational impact.
- Define implementation slices, ownership, worktree isolation, sequencing, and rollback or recovery behavior.
- Specify unit, integration, architecture, contract, and end-to-end testing responsibilities.
- Mark API impact and route applicable work through `$contract-first-openapi` before implementation.
- Record assumptions and decisions that require human approval.
- Save the specification under `docs/refinement/` and maintain traceability to story rules and acceptance criteria.
- Do not implement production behavior during refinement.

