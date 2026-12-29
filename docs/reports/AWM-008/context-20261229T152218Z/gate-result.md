# AWM-008 — Application context validation

| Field | Value |
|---|---|
| Execution | [context-20261229T152218Z](execution-plan.md) · [AWM-008](../../../kanban/tasks/AWM-008.md) · attempt 1 |
| Checker | workflow_manager · context-20261229T152218Z-checks |
| Candidate | `task/AWM-008` at `d3a9e21` based on `e9532ae` |
| Build | Gradle 9.9.4 · Kotlin 2.4.21 · JDK 25 target |
| Worktree at test time | `../ai-workflow-monitor-awm-008` |
| Test outcome | **PASSED** for the database-independent full application context |
| Delivery | **BLOCKED** pending mandatory coverage, static analysis and dependency checks |

## What changed

The test still uses `@SpringBootTest` and loads the application and WebFlux dispatcher. The imported test-only R2DBC factory supplies the PostgreSQL dialect metadata that Spring Data needs. The test verifies the real Spring `DatabaseClient` uses that factory. Attempting to open a connection fails immediately. There is no replacement production URL, disabled application configuration or new dependency. The test does not claim database connectivity. [AWM-009](../../../kanban/tasks/AWM-009.md) owns the PostgreSQL integration test.

## Execution evidence

All times below are UTC on 2026-12-29. Commands used `--console=plain` in the isolated build at `.kotlin/awm-008` with the existing local wrapper JAR, unchanged build scripts and linked worktree sources. The focused command is `./gradlew test --tests '*AiWorkflowMonitorApplicationTests'`.

| Time | Run | Exit | Observation |
|---|---|---:|---|
| 15:24:27–15:24:34 | Focused RED on `e9532ae` | 1 | The existing context test failed because Spring could not determine a suitable R2DBC connection URL. |
| 15:24:53–15:25:00 | Focused GREEN | 0 | A local test configuration supplied the offline factory. All three wiring assertions passed. |
| 15:25:44–15:25:50 | Focused refactor with `--rerun-tasks` | 0 | Direct import replaced the extra configuration class. One test ran with no errors, failures or skips. |
| 15:26:01–15:26:03 | `./gradlew assemble` | 0 | Passed |
| 15:26:03–15:26:08 | `./gradlew test` | 0 | The entire candidate suite ran. One test passed. |
| 15:26:08–15:26:10 | `./gradlew check` | 0 | Passed using the just-completed test result. |
| 15:26:10–15:26:20 | `./gradlew koverVerify` | 1 | Task unavailable. The 95% threshold is unverified. |
| 15:26:20–15:26:22 | `./gradlew detekt` | 1 | Task unavailable. Static analysis is pending. |
| 15:26:22–15:26:23 | `./gradlew dependencyCheckAnalyze` | 1 | Task unavailable. Dependency scanning is pending. |
| 15:26:09–15:26:26 | Combined `./gradlew check` | 0 | All 95 tests passed with no errors or skips. |

The combined build in `.kotlin/combined-008-Rbmxti` used the candidate with the changed Kotlin sources from `915bb54`, `cc73a76`, `8cd7911`, `bfdde83` and `f5be24b`. It ran one context, nine access, twelve retention, 21 workload, 20 history and 32 recovery tests. This was an isolated compatibility check. No implementation branches were merged. Each build produced JUnit XML under `build/test-results/test` and HTML under `build/reports/tests/test`.

## Handoff

No domain or architecture code, external integration, HTTP contract or migration changed in this test-only candidate. Architecture, integration, OpenAPI and migration gates are not applicable. The workflow release configuration has its own real Git fixture tests. No automated check substitutes for the missing tools. Revalidate with [AWM-011](../../../kanban/tasks/AWM-011.md), [AWM-012](../../../kanban/tasks/AWM-012.md), [AWM-013](../../../kanban/tasks/AWM-013.md) and [AWM-014](../../../kanban/tasks/AWM-014.md) before independent reviews and Product Owner acceptance.

## Worktree maintenance

The owner separately requested reusable slots under SLOT-008. The workflow change is isolated from the Kotlin test change. Its initial RED run produced two missing-release errors and a failed configuration assertion. After implementation, all 47 workflow tests passed at 15:29:42 UTC. The tests use real temporary Git repositories. They verify preservation of the task branch and full revision, the card history, and refusal to remove active, dirty, ignored-file, mismatched and locked checkouts. The workflow, worktree, Kanban and English documentation validators passed. No hook or external service is required.

## POLICY-008 follow-up

The owner approved releasing clean checkouts when validation ends blocked. The initial workflow tests exposed the missing blocked-release path and the lack of retained revision checks. After the change, all 52 workflow tests passed. At 16:12:09–16:12:22 UTC, `./gradlew check --rerun-tasks --console=plain` passed again on the candidate with one test and no skips. The isolated test patch also passed `git apply --check` against main.

At 16:14:38 UTC, the manager released the idle checkouts for AWM-001, AWM-002 and AWM-008 after verifying their branches and preserving local build artifacts. The AWM-008 branch remains at `6949f37` with the test commit `d3a9e21`. Local candidate and combined test results remain under `.kotlin/retained-AWM-008-6949f37/.kotlin/` in the main checkout. These generated files are ignored by Git. The cards retain full revisions, reports and unresolved checks.

[Foundation gate prerequisites](../../../kanban/product-discovery-input-tasks.md#foundation-gate-prerequisites) allow AWM-011, AWM-012 and AWM-014 to start. AWM-013 awaits the AWM-012 compatibility result. GATE-008 remains open. Independent reviews and Product Owner acceptance are pending.
