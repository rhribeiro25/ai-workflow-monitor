---
name: test-engineering
description: Design and write RED tests for assigned Kotlin unit, integration, contract or ArchUnit boundaries. Use independent-review for Aria's read-only quality assessment.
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

Choose the case most likely to distinguish the intended rule from a plausible defect. For a unit test, use a boundary value and its nearest counterexample. For integration, allocate per-worktree resources and verify cleanup on failure. For a stream, control scheduling and assert cancellation or duplicate delivery without sleeps. For ArchUnit, verify the production class selection is nonempty and a representative forbidden dependency fails.

Return the failing assertion, expected reason, focused command, test count and sanitized evidence reference to the implementation owner. Report an environment error separately from a behavior failure. Keep edits inside the assigned test scope.

