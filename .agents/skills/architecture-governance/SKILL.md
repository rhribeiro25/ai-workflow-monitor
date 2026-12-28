---
name: architecture-governance
description: Define module boundaries, domain invariants, ports and architecture decisions during design and refinement. Use independent-review for Yuki's delivery verdict.
---

# Architecture governance

Read the relevant boundaries and accepted decisions in `docs/architecture/hybrid-multi-agent-workflow.md` with the active story, refinement and module graph.

- Establish bounded contexts and ubiquitous language before tactical DDD patterns.
- Keep the domain independent of Spring, Reactor, R2DBC, Jackson, filesystem, transport, Git, and Codex DTOs.
- Define narrow driving and driven ports owned by the core; translate external models at adapter edges.
- Keep aggregates small, invariants explicit, value objects immutable, and repositories limited to aggregate roots or justified durable state.
- Assess SRP, OCP, LSP, ISP, DIP, coupling, cohesion, and dependency direction.
- Apply Adapter, Repository, Strategy, Observer, State, Factory, Command, or other patterns only for demonstrated forces.
- Use Kotlin coroutines in application logic and confine Reactor interop to adapter boundaries.
- Record material decisions in `docs/architecture/decisions/` and encode enforceable boundaries with ArchUnit.

Trace one accepted scenario and one failure from the driving port to the affected resource. Check where authorization, cancellation, retries and idempotency belong. A monitoring outage must leave workflow authority with orchestration. Show how a fake adapter can exercise the same core invariant.

Return the changed dependency edges, invariant owner, rejected simpler option, and one executable boundary check with its production class scope. Distinguish a proposed ADR from an accepted decision.

Use the installed DDD, hexagonal-architecture, design-patterns, and ArchUnit skills for deeper mode-specific guidance when relevant.

