---
name: deterministic-quality-gates
description: Execute this project's build, tests, coverage, static analysis, security, contract, migration, and documentation checks and report immutable evidence without modifying implementation.
---

# Deterministic quality gates

- Execute the repository-defined commands in the correct worktree and environment.
- Capture command, tool version, start/end time, exit code, and report/artifact paths.
- Evaluate build, unit, integration, ArchUnit, coverage, static analysis, security, OpenAPI, migration, and documentation gates as applicable.
- Enforce at least 95% line coverage for the configured production-code scope.
- Report `PASSED`, `FAILED`, `BLOCKED`, or `NOT_APPLICABLE` with a rule-based explanation.
- Never edit source, tests, thresholds, scanners, contracts, or configuration to manufacture a pass.
- Hand failures directly to the responsible owner with concise reproducible evidence.
- Preserve failed attempts; a retry creates new evidence.

