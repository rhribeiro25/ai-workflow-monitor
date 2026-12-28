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
- For asynchronous changes, trace ownership from caller through cancellation and cleanup. Propagate cancellation, confine blocking calls to a bounded I/O adapter, and test slow consumers or partial failures where relevant. Check the effect of retries on writes.
- At input boundaries validate authority and scope before I/O. Use bounded reads, argument lists for subprocesses and safe error categories. Never copy provider payloads or credentials into exceptions or evidence.
- Start with the narrowest affected Gradle module and test selector. Confirm the test actually ran. Expand to affected consumers and repository gates after GREEN. Back performance claims with comparable measurements.
- Do not weaken tests, coverage, security, contracts, or architecture rules to obtain a pass.
- Capture commands and results needed for TDD and acceptance evidence.

