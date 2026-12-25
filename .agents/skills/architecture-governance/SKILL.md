---
name: architecture-governance
description: Design or assess this project's hexagonal boundaries, DDD model, SOLID qualities, concurrency policy, and justified design patterns while preventing framework and provider leakage.
---

# Architecture governance

Read `docs/architecture/hybrid-multi-agent-workflow.md` and the active story/refinement.

- Establish bounded contexts and ubiquitous language before tactical DDD patterns.
- Keep the domain independent of Spring, Reactor, R2DBC, Jackson, filesystem, transport, Git, and Codex DTOs.
- Define narrow driving and driven ports owned by the core; translate external models at adapter edges.
- Keep aggregates small, invariants explicit, value objects immutable, and repositories limited to aggregate roots or justified durable state.
- Assess SRP, OCP, LSP, ISP, DIP, coupling, cohesion, and dependency direction.
- Apply Adapter, Repository, Strategy, Observer, State, Factory, Command, or other patterns only for demonstrated forces.
- Use Kotlin coroutines in application logic and confine Reactor interop to adapter boundaries.
- Record material decisions in `docs/architecture/decisions/` and encode enforceable boundaries with ArchUnit.

Use the installed DDD, hexagonal-architecture, design-patterns, and ArchUnit skills for deeper mode-specific guidance when relevant.

