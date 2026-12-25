---
name: kotlin-tdd-implementation
description: Implement approved behavior in idiomatic Kotlin using evidence-backed RED-GREEN-REFACTOR, null safety, immutability, structured concurrency, and the project's architecture boundaries.
---

# Kotlin TDD implementation

- Work only from approved story, refinement, and applicable contract artifacts.
- Confirm file/component ownership and use the assigned worktree without reverting unrelated changes.
- RED: add the smallest meaningful failing test and execute it to confirm the expected failure.
- GREEN: implement the minimum behavior and run focused plus relevant regression tests.
- REFACTOR: improve names, cohesion, duplication, and boundaries without changing behavior; rerun tests.
- Prefer immutable domain types, explicit null handling, intention-revealing names, and structured concurrency.
- Keep Reactor, Spring, persistence, filesystem, and provider types at adapter edges.
- Do not weaken tests, coverage, security, contracts, or architecture rules to obtain a pass.
- Capture commands and results needed for TDD and acceptance evidence.

