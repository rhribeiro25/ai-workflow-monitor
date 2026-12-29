# AWM-003 — Reference workload validation

| Field | Value |
|---|---|
| Result | **BLOCKED** before independent reviews |
| Workflow execution | `workload-20261228T190308Z` |
| Item and attempt | [AWM-003](../../../kanban/tasks/AWM-003.md), attempt 1 |
| Checker | workflow_manager using deterministic commands |
| Candidate | `task/AWM-003` at `6f1f7b6` based on `c0aa988` |
| Worktree | `../ai-workflow-monitor-awm-003` |
| Tools | Gradle 9.9.4, Kotlin 2.4.21, JDK 25 toolchain |
| Fixture tests | 2026-12-28T19:03:58Z through 2026-12-29T10:05:33Z, resumed across sessions |
| Repository Gradle checks | 2026-12-29T10:05:44Z through 2026-12-29T10:06:01Z |

## What the tests establish

The [approved workload](../../../architecture/decisions/AWM-003-reference-workload.md) runs as a deterministic test fixture under [dossier §28](../../../kanban/product-discovery-input.md#28-separately-authorized-reference-workload). All observations in the tests are synthetic. Application latency, database performance and delivery reliability remain unmeasured.

Run `./gradlew test --tests '*ReferenceWorkloadTest'` in the candidate worktree with the Gradle wrapper available. The validation run used an isolated build under `.kotlin/awm-003` with the existing wrapper, unchanged build configuration and a symlink to the candidate sources. The latest local XML evidence is in its `build/test-results/test/` directory.

- A repeatable seed yields 100,000 distinct records split evenly across two projects. Three independent continuous trials each schedule 7,200 events for three executions. Tests check spacing, the 30-second burst and actual UTF-8 envelope sizes.
- The scorer tests 36,000 expected event/subscriber pairs per trial. Each subscriber needs 6,840 timely observations. The tests reject missing admissions, rejected submissions, duplicates, insufficient correlations, isolation violations and incorrect evidence among 1,003 completed executions.
- Fault plans cover 72 repeated submissions, lost acknowledgement, a late update after completion, a producer outage and subscriber recovery. Longer gaps vary checkpoint age over the same 100 missed updates. Tests distinguish replay from historical recovery and reject disclosure after revocation or deletion.

## Execution evidence

| Step | Exit | Observation |
|---|---:|---|
| Focused RED and GREEN | 1 then 0 | An empty schedule failed the 7,200-event assertion. The first four fixture tests then passed. Three more failed against unmodified delivery and passed with fault plans. |
| Scorer RED and GREEN | 1 then 0 | Eight checks failed against an empty report. A collection type mismatch blocked compilation on resume. Correcting it produced 15 passing tests. |
| Additional boundaries | 1 then 0 | Tests exposed missing retry rejection, stalled peer and delayed disclosure checks. All 19 passed after corrections. |
| Refactor | 0 | `./gradlew test --tests '*ReferenceWorkloadTest' --console=plain --rerun-tasks` ran 21 tests with zero skips, errors or failures. |
| Build | 0 | `./gradlew assemble --console=plain` succeeded. |
| Regression | 1 each | `./gradlew test --console=plain` and `./gradlew check --console=plain` each ran 22 tests. Only `AiWorkflowMonitorApplicationTests.contextLoads` failed because Spring could not determine a suitable R2DBC connection URL. |
| Coverage | 1 | `./gradlew koverVerify --console=plain` unavailable. The 95% threshold remains unverified. |
| Static analysis | 1 | `./gradlew detekt --console=plain` unavailable. |
| Dependency scan | 1 | `./gradlew dependencyCheckAnalyze --console=plain` unavailable. |

The workflow, worktree, Kanban and English documentation validators passed, as did 39 workflow tests. The candidate changes three Kotlin test files. It introduces no production domain class, integration boundary, HTTP contract or migration requiring additional conditional gates.

An isolated compilation with the policy sources and tests from `4560b34` and `af0a7e8` also passed. The command `./gradlew test --tests '*PolicyTest' --tests '*ReferenceWorkloadTest' --console=plain` ran 42 tests with zero failures or skips. This check did not merge either policy branch.

## Task identity verification on 2026-12-29

At `07f9fe5` the workload uses AWM-001, AWM-002 and AWM-003. The focused test now checks the three IDs explicitly. It failed on the previous identities and all 21 tests passed after updating the fixture. The command was `./gradlew test --tests '*ReferenceWorkloadTest' --console=plain --rerun-tasks`.

An isolated build combined this revision with the unchanged policy sources from `4560b34` and `af0a7e8`. All 42 focused tests passed with no skips. The full `./gradlew check --console=plain` ran 43 tests. Only `AiWorkflowMonitorApplicationTests.contextLoads` failed because Spring could not determine a suitable R2DBC connection URL. The implementation remains blocked.

## Handoff

Engineering must resolve [AWM-008](../../../kanban/tasks/AWM-008.md) and supply the checks tracked by [AWM-011](../../../kanban/tasks/AWM-011.md), [AWM-012](../../../kanban/tasks/AWM-012.md), [AWM-013](../../../kanban/tasks/AWM-013.md) and [AWM-014](../../../kanban/tasks/AWM-014.md). Revalidate before clearing GATE-003. Independent reviews, Product Owner acceptance and integration remain pending.
