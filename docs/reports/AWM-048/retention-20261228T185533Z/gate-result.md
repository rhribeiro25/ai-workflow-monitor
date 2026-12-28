# AWM-048 — Retention policy validation

| Field | Value |
|---|---|
| Result | **BLOCKED** before independent review |
| Workflow execution | `retention-20261228T185533Z` |
| Item and attempt | [AWM-048](../../../kanban/tasks/AWM-048.md), attempt 1 |
| Checker | workflow_manager using deterministic commands |
| Candidate | `task/AWM-048` at `77fedc0` based on `89bc458` |
| Worktree | `../ai-workflow-monitor-awm-048` |
| Tools | Gradle 9.9.4, Kotlin 2.4.21, JDK 25 toolchain |
| Execution interval | 2026-12-28T18:56:26Z to 2026-12-28T18:58:30Z |

## Scope and evidence

The [retention decision](../../../architecture/decisions/AWM-002-retention.md) and [refinement](../../../kanban/product-discovery-input.md#27-separately-authorized-retention-policy) cover elapsed time and eligibility. Tests use UTC instants spanning leap day, exercise both sides of each cutoff to nanosecond precision and check acknowledgement, missing permissions, operation mismatch, scope mismatch, deleted history and sanitization failure. Trusted callers must supply current owner authorization, scope confirmation, sanitization outcomes and original timestamps. The policy performs no storage, deletion or export operations.

The isolated Gradle project under `.kotlin/awm-048` used the existing wrapper and unchanged build files, with `src` linked to the worktree sources. The latest local XML reports are in that directory under `build/test-results/test/`.

| Step | Command | Exit | Observation |
|---|---|---:|---|
| RED | `./gradlew test --tests '*RetentionPolicyTest' --console=plain` | 1 | The history assertion failed one nanosecond before the 30-day cutoff on the deny-all baseline. The expanded suite failed 8 of 12 tests on that baseline. |
| GREEN | Same focused command | 0 | All 12 tests passed. |
| REFACTOR | Same focused command | 0 | All 12 passed after sharing the lifetime and permission checks. No skips. |
| Build | `./gradlew assemble --console=plain` | 0 | Application assembled. |
| Unit suite | `./gradlew test --console=plain` | 1 | 12 retention tests passed. The existing Spring context test failed. |
| Regression | `./gradlew check --console=plain` | 1 | 1 of 13 failed. Spring could not determine a suitable R2DBC connection URL. |
| Architecture | `./gradlew archTest --console=plain` | 1 | BLOCKED, task missing. |
| Coverage | `./gradlew koverVerify --console=plain` | 1 | BLOCKED, task missing. The 95% threshold is unverified. |
| Static analysis | `./gradlew detekt --console=plain` | 1 | BLOCKED, task missing. |
| Dependency scan | `./gradlew dependencyCheckAnalyze --console=plain` | 1 | BLOCKED, task missing. |

The workflow, worktree, Kanban and English documentation validators passed. All 39 workflow tests passed. The standalone policy changes no integration boundary, HTTP contract or migration.

## Supplementary checks

- `jdeps -verbose:class -filter:none` on all five compiled domain classes found 23 referenced types. They were confined to the domain, Java language and time types, Kotlin and annotations. ArchUnit remains outstanding.
- In a disposable copy, six mutations changed the cutoff to inclusive or removed the scope, confirmation, sanitization, acknowledgement or deletion guard. The same twelve tests caught each mutation with 4, 1, 1, 1, 1 and 3 failures respectively.
- An isolated compilation combined the candidate with the two policy and test files from `task/AWM-047` at `4560b34`. Running `./gradlew test --tests '*PolicyTest' --console=plain` passed all 21 cases. The application still needs to connect these policies.

## Handoff

Engineering must resolve [AWM-008](../../../kanban/tasks/AWM-008.md) and supply the gates tracked by [AWM-010](../../../kanban/tasks/AWM-010.md), [AWM-011](../../../kanban/tasks/AWM-011.md), [AWM-012](../../../kanban/tasks/AWM-012.md), [AWM-013](../../../kanban/tasks/AWM-013.md) and [AWM-014](../../../kanban/tasks/AWM-014.md). Revalidate before clearing GATE-048. Independent reviews, Product Owner acceptance and integration remain pending.
