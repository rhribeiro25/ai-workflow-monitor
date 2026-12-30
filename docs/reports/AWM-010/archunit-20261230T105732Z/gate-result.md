# AWM-010 — Architecture gate verification

**The architecture gate passed. Delivery remains blocked by shared checks.** Candidate `53a792d633cfbd42ad4115c3e770312be7a14ea5` on `task/AWM-010` includes the owner-accepted AWM-008 test patch at `decdb38` and the Gradle and architecture test changes. Base `3b5a7e3`. [Plan](execution-plan.md) · [Card](../../../kanban/tasks/AWM-010.md) · Execution `archunit-20261230T105732Z` · attempt 1 · check execution `archunit-checks`.

## What runs

Run `./gradlew archTest` or `./gradlew check`. The [ArchUnit 1.5.1 JUnit 6 engine](https://www.archunit.org/userguide/html/000_Index.html) runs only under `archTest`. The regular `test` task selects the remaining engines. Each task has separate JUnit XML and HTML reports. The assembled Boot JAR contained neither ArchUnit nor the architecture test class.

The suite imports only the production class directories supplied by Gradle. Three tests require the real application entry point, check that domain classes have no direct dependencies on the listed infrastructure types, and detect cycles between exact package names, including siblings within one context. No empty-rule allowance is enabled. The standalone application currently has only the composition root. The combined fixture also exercised [AWM-004](../../AWM-004/sanitizer-20261230T104825Z/gate-result.md) domain classes. The gate checks compiled dependencies. Reflective access and future port or context API rules are outside this initial scope.

## Evidence

All times are UTC on 2026-12-30. JDK 25, Gradle 9.9.4 and Kotlin 2.4.21. Commands below used `./gradlew --max-workers=2 --console=plain`. Each copy used isolated build outputs and the existing Gradle wrapper JAR.

| Input and tasks | Time | Exit | Observation |
|---|---|---:|---|
| Baseline · `test --tests '*AiWorkflowMonitorApplicationTests'`, then `check` | 11:01:10–11:01:23 | 0 each | AWM-008 context test passed. |
| Baseline · `archTest` | 11:01:23–11:01:24 | 1 | RED. Task absent. |
| Initial negative control · `classes`, then `archTest` after adding the rules | 11:01:39–11:02:20 | 0, 1 | The violations compiled. Both domain isolation and sibling cycle tests failed as required. |
| Clean copy · `archTest` | 11:02:31–11:02:35 | 0 | Three tests passed. |
| Boundary control · `archTest` before and after refining the predicate | 11:02:59–11:03:24 | 1 each | Initially rejected URI and Serializable and missed FileChannel. The correction flagged only FileChannel and removed deprecated Gradle task registration. |
| First combined copy · `assemble test archTest check --continue --rerun-tasks` | 11:03:36–11:04:19 | 0 | The extra source set inflated Kover by 24 test lines. Replaced it with separate engines in the standard test source set. |
| Initial test-only control · `test archTest` | 11:04:31–11:04:53 | 1 | ArchUnit passed. Spring discovered the deliberately annotated test class and failed to inject a Path. Repeated with ordinary fields and no component annotation. |
| Final candidate · `archTest`, then `test archTest` | 11:05:42–11:05:58 | 0 each | Three architecture tests and one application test passed. The second invocation reused current architecture outputs. |
| Final negative control · `archTest` | 11:06:13–11:06:21 | 1 | Seven prohibited references and the sibling cycle appeared in the two expected failures. |
| Final test-only control · `test archTest` | 11:06:21–11:06:37 | 0 | Test-only dependencies were ignored. Production URI and Serializable values passed. |
| Final candidate · `assemble`, `test`, `check` | 11:06:37–11:06:47 | 0 each | Built successfully. The check graph included both test tasks. |
| Final candidate · `koverVerify`, `detekt`, `dependencyCheckAnalyze` | 11:06:47–11:06:52 | 1 each | BLOCKED. The three tasks are absent on the standalone branch. |
| Final combined copy · `assemble test archTest check --continue --rerun-tasks` | 11:05:54–11:06:53 | 0 | All 19 tests passed without skips. Detekt reported zero errors. Kover covered 53/53 production lines and excluded the test code through standard source placement. |
| Empty import · `-I missing.gradle archTest` | 11:07:12–11:07:20 | 1 | Directing the import to an empty directory failed all three checks, including the application anchor. |
| Combined · `dependencyCheckAnalyze` | 11:06:53–11:07:16 | 1 | FAILED. 231 dependencies, three blocking IDs. Gitleaks passed on 485 files. |
| Combined · `-I ../test-scan.gradle dependencyCheckAnalyze` | 11:07:23–11:07:38 | 1 | Supplemental scan including tests covered 280 dependencies. Zero findings on five ArchUnit artifacts. Same three blocking IDs. Gitleaks passed on 486 files. |

## Reproduce the controls

Use fresh copies of the candidate's Gradle files and `src`. For the negative control add a disposable production class in `intake.domain` with Spring Component, Path, FileChannel, Jackson 3 ObjectMapper, R2DBC Connection, Reactor Flux and HTTP HttpClient dependencies. Add two classes referencing each other in `planning.one` and `planning.two`. Run the same task on a clean copy. For test isolation place the forbidden fields only under test sources. None of these fixtures is shipped.

The final combined fixture overlays the candidate's ArchUnit dependency, test task configuration and architecture test onto the [AWM-004 combined build](../../AWM-004/sanitizer-20261230T104825Z/gate-result.md#task-branch-and-combined-checks). Use a disposable Git fixture for Gitleaks. Set `skipTestGroups` to false and use a separate output directory for the supplemental scan only. No project scanner settings changed.

| Evidence | SHA-256 |
|---|---|
| Candidate architecture XML | `ca12344bacea918acd3ea015e1716719486b04f82749f5fbc3585fa7b02824a1` |
| Negative control XML | `fc0bc6d77c8c5004c22501dd8239c6025896c9c2553825a73490fb2c50ba8d0b` |
| Combined architecture XML | `e832e3781bb20d044c7eff3d5b6da0a584cad87b7db923b82ca8a827835518a6` |
| Combined dependency JSON | `b5bf31df32dbec59f3062018a64bb6fbbd54d52e380a25efe59dcda62cce9728` |
| Supplemental dependency JSON | `c2de75f5fefd9fa8571e5a458f71a796522e646346d33dfb43c7770e75ff7fc6` |

## Handoff

Keep [AWM-014](../../../kanban/tasks/AWM-014.md) blocked on CVE-2020-9493, CVE-2022-23307 and CVE-2022-3171. Revalidate when the shared tools are integrated and the security gate passes. No security exception was added. Independent reviews, Product Owner acceptance, PR readiness and CI are pending.

The manager released the clean checkout and preserved local evidence under `.kotlin/retained-AWM-010-53a792d/.kotlin/`. The final standalone, negative and combined copies are `split`, `splitRed` and `integrated`. See `build/test-results/archTest/` and `build/reports/` in each applicable copy.
