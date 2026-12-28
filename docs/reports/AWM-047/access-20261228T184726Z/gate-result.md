# AWM-047 — Project authorization validation

| Field | Value |
|---|---|
| Result | **BLOCKED** before independent review |
| Workflow execution | `access-20261228T184726Z` |
| Item and attempt | [AWM-047](../../../kanban/tasks/AWM-047.md), attempt 1 |
| Checker | workflow_manager using deterministic commands |
| Candidate | `task/AWM-047` at `64ab550` based on `797b99c` |
| Worktree | `../ai-workflow-monitor-awm-047` |
| Tools | Gradle 9.9.4, Kotlin 2.4.21, JDK 25 toolchain |
| Execution interval | 2026-12-28T18:48:33Z to 2026-12-28T18:50:38Z |

## Scope and evidence

The [approved access matrix](../../../architecture/decisions/AWM-001-access-model.md) and [refinement](../../../kanban/product-discovery-input.md#26-separately-authorized-project-access-policy) cover a stateless decision against the authenticated principal, requested project, operation and current grant. The application still needs an adapter to supply trusted, up-to-date grants and enforce each decision. No dependency, endpoint, credential, database or subscription implementation changed.

Gradle ran in the task worktree under `.kotlin/awm-047` using the existing wrapper and unchanged build files with `src` linked to the worktree sources. This isolated generated output from tracked Gradle caches and build reports. The latest local XML reports are in that directory under `build/test-results/test/`.

| Step | Command | Exit | Observation |
|---|---|---:|---|
| RED | `./gradlew test --tests '*ProjectAccessPolicyTest' --console=plain` | 1 | The granted owner history assertion failed against a deny-all baseline. The expanded suite then failed 5 of 9 tests on that baseline. |
| GREEN | Same focused command | 0 | All 9 passed with the project, principal, revocation and role checks. |
| REFACTOR | Same focused command | 0 | All 9 passed with explicit denial guards. No skipped tests. |
| Build | `./gradlew assemble --console=plain` | 0 | Application assembled. |
| Unit suite | `./gradlew test --console=plain` | 1 | 9 policy tests passed. The existing Spring context test failed. |
| Regression | `./gradlew check --console=plain` | 1 | 1 of 10 failed. Spring could not determine a suitable R2DBC connection URL. |
| Architecture | `./gradlew archTest --console=plain` | 1 | BLOCKED, task missing. |
| Coverage | `./gradlew koverVerify --console=plain` | 1 | BLOCKED, task missing. The 95% threshold is unverified. |
| Static analysis | `./gradlew detekt --console=plain` | 1 | BLOCKED, task missing. |
| Dependency scan | `./gradlew dependencyCheckAnalyze --console=plain` | 1 | BLOCKED, task missing. |

The workflow, worktree, Kanban and English documentation validators passed. All 39 workflow tests passed. Integration, OpenAPI and migration gates are inapplicable to this isolated domain policy.

## Supplementary checks

- `jdeps -verbose:class -filter:none` on all seven compiled access domain classes found 26 distinct referenced types, all within the domain, Java language types, Kotlin or annotations. The mandatory ArchUnit task remains outstanding.
- Five independent mutations in a disposable copy removed project matching, principal matching, revocation, the owner role restriction or blank principal rejection. Running the same nine tests against each copy caught all five changes, with 1, 1, 2, 1 and 1 failures respectively. The candidate remained unchanged.

## Handoff

Engineering must resolve [AWM-008](../../../kanban/tasks/AWM-008.md) and supply the gates tracked by [AWM-010](../../../kanban/tasks/AWM-010.md), [AWM-011](../../../kanban/tasks/AWM-011.md), [AWM-012](../../../kanban/tasks/AWM-012.md), [AWM-013](../../../kanban/tasks/AWM-013.md) and [AWM-014](../../../kanban/tasks/AWM-014.md). Revalidate the combined revision before clearing GATE-047. Independent reviews, Product Owner acceptance and integration remain pending.
