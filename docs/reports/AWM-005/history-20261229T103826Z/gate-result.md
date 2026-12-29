# AWM-005 — Historical execution query validation

| Field | Value |
|---|---|
| Result | **BLOCKED** before independent reviews |
| Workflow execution | [history-20261229T103826Z](execution-plan.md) |
| Task and work item | [AWM-005](../../../kanban/tasks/AWM-005.md) · attempt 1 |
| Checker execution | workflow_manager · history-20261229T103826Z-checks |
| Candidate | `task/AWM-005` at `f490bf7` based on `e52dbae` |
| Worktree | `../ai-workflow-monitor-awm-005` |
| Toolchain | Gradle 9.9.4, Kotlin 2.4.21, JDK 25 target |
| Window | 2026-12-29T10:40:45Z to 2026-12-29T10:44:34Z |

## Scope and reproducibility

The [approved examples](../../../architecture/decisions/AWM-005-historical-filters.md#acceptance-examples-for-ac-012) apply to an in-memory policy over trusted, sanitized inputs. A trusted caller supplies the current owner grants, attempts, observation time, page cap and initial deadline. The policy freezes ordered project and execution keys. It reads current records for each page, omits deleted and expired attempts and checks authorization before returning rows. Fixed ordering and query binding prevent a continuation from switching searches.

The isolated build under `.kotlin/awm-005` used the existing local wrapper JAR, unchanged build scripts and a link to the worktree source tree. Run the Gradle commands below there with `--console=plain`. Test evidence is in `build/test-results/test/TEST-*.xml` and `build/reports/tests/test/index.html` under that directory. The checkout uses tracked build outputs, so this run kept generated files separate.

## Test-first evidence

Times below are UTC on 2026-12-29. Each row represents a separate execution.

| Time | Command | Exit | Observation |
|---|---|---:|---|
| 10:40:45–10:40:47 | `./gradlew test --tests '*HistoryQueryPolicyTest.matchesCombinedFiltersOnce'` | 1 | The empty baseline returned no attempts. Expected E01 once. |
| 10:41:08–10:41:10 | `./gradlew test --tests '*HistoryQueryPolicyTest.matchesCombinedFiltersOnce'` | 0 | The combined filters selected E01 once despite two HIGH findings. |
| 10:42:12–10:42:14 | `./gradlew test --tests '*HistoryQueryPolicyTest'` | 1 | 15 of 17 tests failed against the first rule, including page, authorization and range cases. |
| 10:42:41–10:42:44 | `./gradlew test --tests '*HistoryQueryPolicyTest'` | 0 | All 17 passed after implementing matching, ordered snapshots and eligibility. |
| 10:43:06–10:43:09 | `./gradlew test --tests '*HistoryQueryPolicyTest'` | 1 | Two of 20 failed. Partial grant loss triggered restart and a stale copy survived deletion. |
| 10:43:17–10:43:19 | `./gradlew test --tests '*HistoryQueryPolicyTest'` | 0 | All 20 passed after enforcing denial and project-scoped deletion precedence. |
| 10:43:48–10:43:51 | `./gradlew test --tests '*HistoryQueryPolicyTest' --rerun-tasks` | 0 | After separating eligibility and cursor traversal, 20 passed with zero skips or errors. |

The tests cover all seven filters, OR within selections, AND across filters, independent attempts, retained selections for empty results, UTC half-open intervals, ties, refresh-only insertions, missing and deleted records, revocation, exact 30-day expiry, query and principal binding, unknown handles and original deadlines. They establish no production throughput, UI or storage guarantees.

## Candidate gates

| Time | Command | Exit | Result |
|---|---|---:|---|
| 10:44:04–10:44:06 | `./gradlew assemble` | 0 | Passed |
| 10:44:06–10:44:10 | `./gradlew test` | 1 | 20 passed. Only `AiWorkflowMonitorApplicationTests.contextLoads` failed. |
| 10:44:10–10:44:16 | `./gradlew check` | 1 | Same failure. Spring could not determine a suitable R2DBC connection URL. |
| 10:44:16 | `./gradlew archTest` | 1 | Task unavailable. Domain isolation gate blocked. |
| 10:44:16–10:44:17 | `./gradlew koverVerify` | 1 | Task unavailable. The 95% threshold is unverified. |
| 10:44:17–10:44:18 | `./gradlew detekt` | 1 | Task unavailable. Static analysis blocked. |
| 10:44:18–10:44:19 | `./gradlew dependencyCheckAnalyze` | 1 | Task unavailable. Dependency scan blocked. |
| 10:44:29–10:44:34 | `./gradlew check` on clean baseline `e52dbae` | 1 | The sole baseline test failed with the same missing R2DBC URL in `.kotlin/baseline-005`. |

On the candidate, `git diff --check main...HEAD`, the workflow, Kanban, worktree and English documentation validators, and all 43 workflow tests passed at 10:44:11–10:44:15 UTC. Integration, OpenAPI and migration checks are not applicable because the change introduces no adapter, HTTP contract or database change.

## Handoff

Engineering owns [AWM-008](../../../kanban/tasks/AWM-008.md) and [AWM-010](../../../kanban/tasks/AWM-010.md) through [AWM-014](../../../kanban/tasks/AWM-014.md). Revalidate the candidate after the context and toolchain fixes. Keep the implementation in blocked validation until mandatory checks pass. Aria, Yuki, Sofia and Product Owner acceptance have not run for this code. The earlier decision approval covers documentation only.
