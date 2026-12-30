# AWM-011 — Execution plan

| Field | Value |
|---|---|
| Execution | `coverage-20261229T161647Z` · attempt 1 · 45 minutes |
| Scope | [Task card](../../../kanban/tasks/AWM-011.md) · [Task catalog](../../../kanban/product-discovery-input-tasks.md#foundation-gate-prerequisites) |
| Checkout | `../ai-workflow-monitor-awm-011` · `task/AWM-011` · `43c9797` with the AWM-008 test from `d3a9e21` |
| Build | Gradle 9.9.4 · Kotlin 2.4.21 · JDK 25 toolchain · local wrapper JAR · isolated `.kotlin/awm-011` |
| Intake | `workflow_manager` · `intake_gates` · complex cross-branch Gradle coordination · requested `gpt-6.3-astra:high` · observed UNAVAILABLE |
| Implementation | Coordinator owns the isolated Gradle configuration. No model override for local work. |
| Validation | Deterministic commands · [gate results](gate-result.md) |

Enforce 95% Kotlin line coverage and produce both report formats. MAIN-011 adds entry point coverage to the offline test.

First confirm the offline context and run `./gradlew check`. Reproduce the missing task before changing build configuration. Keep each candidate independent, then test the combined configuration in an isolated copy. No domain, adapter, API or migration changes are in scope. Independent reviews and Product Owner acceptance require passing mandatory gates.
