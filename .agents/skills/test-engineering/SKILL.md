---
name: test-engineering
description: Design or implement focused unit, integration, contract, end-to-end, and ArchUnit tests for this project with deterministic isolation, meaningful assertions, and clear ownership.
---

# Test engineering

Choose the smallest appropriate test level:

- **Unit:** domain/application behavior without Spring, network, database, filesystem, Git process, or wall clock.
- **Integration:** real adapter boundaries using PostgreSQL/Testcontainers, WebTestClient, temporary Git repositories/worktrees, or controlled fixtures.
- **Architecture:** ArchUnit rules for domain isolation, adapter direction, provider containment, cycles, and conventions.
- **Contract/end-to-end:** OpenAPI conformance and snapshot-to-live-stream behavior across supported boundaries.

For every test:

- link it to a rule, criterion, risk, or regression;
- make time, randomness, I/O, and concurrency controllable;
- assert observable behavior rather than implementation trivia;
- prove the test fails for the expected reason before production behavior is added when participating in TDD;
- avoid mocks where a small fake or real boundary gives stronger evidence;
- keep fixtures sanitized and reproducible.

