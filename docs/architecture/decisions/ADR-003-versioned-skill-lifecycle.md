# ADR-003 — Versioned Skill Lifecycle and Independent Evaluation

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-12-28 |
| Decision owners | Product, Architecture, and Quality |

## Context

Project skills exist under `.agents/skills/`, but their version, ownership, activation accuracy, output quality, failure behavior, and regression history are not measured. Prompt review alone cannot show whether a skill improves outcomes.

## Proposed decision

Treat each skill as a versioned engineering component with:

- responsibility, activation conditions, scope, non-goals, prerequisites, inputs, outputs, tool permissions, validation, escalation, and completion criteria;
- concise core instructions and selectively loaded references;
- evaluation fixtures stored separately from the skill package;
- baseline-versus-candidate runs using comparable settings and repeated stochastic cases;
- deterministic assertions plus independent qualitative review;
- an owner, release record, compatibility notes, and rollback path.

Use `technical-refinement` as the first pilot because it already has explicit technology, architecture, design-pattern, one-hour sizing, and human-question rules. A logical Skill Architect proposes changes; an independent Skill Evaluator assesses activation, quality, negative cases, adversarial retrieval, tool failure, and isolation. These are roles, not new services.

## Consequences

- Skill changes become reviewable and regressions measurable.
- Evaluation consumes time and model usage, so a representative corpus is preferred over a large unfocused suite.
- Model choice follows benchmark evidence rather than assumption.

## Rejected alternatives

- **Approve skills by prompt inspection only:** does not measure activation or task outcomes.
- **Create many new specialist agents:** increases routing and maintenance complexity without evidence.
- **Set arbitrary performance thresholds now:** there is no repository baseline.

## Approval and validation

Approval requires an agreed fixture corpus and measurement definitions. Release requires passing deterministic assertions, independent review, no new isolation/security regression, and a documented rollback to the previous skill version.
