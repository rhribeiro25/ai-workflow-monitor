# AWM-006 — Reconnect recovery validation

| Field | Value |
|---|---|
| Result | **BLOCKED** before independent review |
| Workflow execution | [reconnect-20261229T104710Z](execution-plan.md) |
| Task and work item | [AWM-006](../../../kanban/tasks/AWM-006.md) · attempt 1 |
| Checker execution | workflow_manager · reconnect-20261229T104710Z-checks |
| Candidate | `task/AWM-006` at `190e453` based on `b4b242c` |
| Worktree | `../ai-workflow-monitor-awm-006` |
| Toolchain | Gradle 9.9.4, Kotlin 2.4.21, JDK 25 target |
| Validation window | 2026-12-29T10:50:40Z through 2026-12-29T15:20:05Z, resumed across sessions |

## Scope and evidence

The [recovery decision](../../../architecture/decisions/AWM-006-reconnect-recovery.md) applies to one authorized subscriber and stream at a time. The caller supplies verified scope, a server checkpoint, a bounded batch, time, a fixed acceptance boundary, previously applied identities and application acknowledgements. The policy returns replay or history progress, indicates gaps or retries and denies invalid or revoked access. Transport, storage, production cursor encoding, client scheduling and performance remain outside this standalone test.

The isolated build under `.kotlin/awm-006` used the existing local wrapper JAR, unchanged build scripts and linked worktree sources. Run the Gradle commands there with `--console=plain`. Reports are under `build/test-results/test/TEST-*.xml` and `build/reports/tests/test/index.html` in the corresponding build directory.

## Test-first evidence

Times are UTC on 2026-12-29. The first selector was `./gradlew test --tests '*ReconnectRecoveryPolicyTest.replaysAtExactlyFifteenMinutes'`. The suite command was `./gradlew test --tests '*ReconnectRecoveryPolicyTest'`.

| Time | Run | Exit | Observation |
|---|---|---:|---|
| 10:50:40–10:50:43 | First RED | 1 | At exactly 900 seconds, expected replay progress at 40 toward 42. The baseline returned denial. |
| 10:50:51–10:50:53 | First GREEN | 0 | Exact-limit replay passed without advancing the applied position. |
| 10:51:06–10:51:08 | Eligibility RED | 1 | 7 of 11 failed on missing, expired, overflowing and invalid checkpoint cases. |
| 10:51:16–10:51:18 | Eligibility GREEN | 0 | All 11 passed, including one millisecond before and after the limit and a two-day disconnect. |
| 10:52:09–10:52:12 | Replay RED | 1 | All seven additional application, gap, access and checkpoint cases failed. |
| 10:52:27–10:52:30 | Replay GREEN | 0 | All 18 passed with bounded contiguous progress. |
| 10:52:58–10:53:01 | Regression RED | 1 | 5 of 26 failed on ambiguity, scope, mid-delivery revocation, deletion precedence and empty history. |
| 10:53:12–10:53:14 | Regression GREEN | 0 | All 26 passed. The synthetic fifth subscriber recovered exactly 100 identities across three streams. |
| 10:53:39–10:53:42 | Boundary RED | 1 | 2 of 32 failed on stale renewal and blank event identity. |
| 10:53:47–10:53:49 | Boundary GREEN | 0 | All 32 passed. A completed batch cannot refresh itself without a fresh high-water check. |
| 10:54:19–10:54:22 | Refactor | 0 | Suite with `--rerun-tasks` ran all 32 without skips, failures or errors after separating indexing and checkpoint advancement. |

## Deterministic gates

| Time | Command | Exit | Result |
|---|---|---:|---|
| 10:54:36–10:54:37 | `./gradlew assemble` | 0 | Passed |
| 10:54:37–10:54:41 | `./gradlew test` | 1 | 32 passed. Only `AiWorkflowMonitorApplicationTests.contextLoads` failed. |
| 10:54:41–10:54:47 | `./gradlew check` | 1 | Same failure. Spring could not determine a suitable R2DBC connection URL. |
| 10:54:47–10:54:48 | `./gradlew koverVerify` | 1 | Task unavailable. The 95% threshold is unverified. |
| 10:54:48 | `./gradlew detekt` | 1 | Task unavailable. Static analysis blocked. |
| 10:54:48–10:54:49 | `./gradlew dependencyCheckAnalyze` | 1 | Task unavailable. Dependency scan blocked. |
| 15:19:21–15:19:23 | Repository validators and workflow suite | 0 | Workflow configuration, Kanban, worktree isolation, English documentation and 43 Python tests passed. The candidate diff passed whitespace checks. |
| 15:19:23–15:19:45 | `./gradlew check` on baseline `b4b242c` | 1 | The sole baseline test reproduced the same R2DBC failure in `.kotlin/baseline-006`. |
| 15:19:45–15:19:47 | `./gradlew archTest` | 1 | Rechecked after resumption. Task unavailable. Domain isolation gate blocked. |
| 15:19:36–15:20:05 | `./gradlew test --tests '*PolicyTest' --tests '*ReferenceWorkloadTest'` | 0 | 94 focused tests passed in an isolated combined build. |

The combined build in `.kotlin/combined-006-MtG7L8` used candidate sources and the changed Kotlin files from `915bb54`, `cc73a76`, `8cd7911` and `bfdde83`. It ran 9 access, 12 retention, 21 workload, 20 history and 32 recovery tests. No branches were merged for this check.

Integration, OpenAPI and migration checks are not applicable because the change introduces no adapter, HTTP contract or database change.

## Handoff

Engineering owns [AWM-008](../../../kanban/tasks/AWM-008.md) and [AWM-010](../../../kanban/tasks/AWM-010.md) through [AWM-014](../../../kanban/tasks/AWM-014.md). Revalidate the isolated policy after the application context and tooling fixes. Aria, Yuki, Sofia and Product Owner acceptance are pending mandatory gate success. The earlier acceptance report covers the decision only.
