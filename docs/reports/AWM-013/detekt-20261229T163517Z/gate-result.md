# AWM-013 — Detekt results

**Detekt passed on the candidate and the combined foundation. Delivery remains blocked by security checks.** The separate compatibility run exposed 22 findings on five pending policy branches.

| Field | Value |
|---|---|
| Execution | [detekt-20261229T163517Z](execution-plan.md) · AWM-013 · attempt 1 · `detekt-checks` |
| Candidate | `task/AWM-013` · `1035f15` on the AWM-008 test baseline `a46e85d` |
| Toolchain | Gradle 9.9.4 · Kotlin 2.4.21 · JDK 25.0.5.1 for Detekt validation · `dev.detekt` 2.0.0-alpha.8 |
| Change | `build.gradle.kts` and `config/detekt/detekt.yml` only. No source changes beyond the approved AWM-008 test patch. |

The [Gradle plugin](https://detekt.dev/docs/next/gettingstarted/gradle/) adds `detekt` to `check`. The configuration builds on the defaults. The [package naming rule](https://detekt.dev/docs/next/rules/naming/#packagenaming) accepts the exact existing root `br.com.rhribeiro.ai_workflow_monitor`. Ordinary package names and all child segments still follow the default pattern. No rule was disabled and no baseline or file exclusion was added.

## Command evidence

Times are UTC on 2026-12-29. Commands ran with `--max-workers=2 --console=plain` in isolated copies under `.kotlin/` using the existing local wrapper JAR. The session resumed at the same candidate revision before the live scan.

| Time | Copy and command | Exit | Observation |
|---|---|---:|---|
| 16:35:17–16:35:38 | `awm-013` · `./gradlew test --tests '*AiWorkflowMonitorApplicationTests'` then `./gradlew check` | 0 | Offline context baseline passed. |
| 16:35:38–16:35:39 | `awm-013` · `./gradlew detekt` | 1 | Task absent before implementation. |
| 16:35:51–16:36:05 | `red` · `./gradlew detekt` | 1 | Default rules flagged seven packages, including both existing files. |
| 16:36:19–16:36:24 | `probes` · `./gradlew check` | 1 | Four invalid packages and one invalid class name failed the build. |
| 16:36:27–16:36:28 | `verified` · `./gradlew detekt` | 0 | Clean candidate. All four report formats generated. |
| 16:36:28–16:36:43 | `verified` · `./gradlew assemble test check --rerun-tasks` | 0 | Eight tasks executed, including Detekt and one passing context test. |
| 16:36:40–16:37:34 | `combined` · foundation check below | 0 | Detekt passed. Kover covered 2/2 lines. One test passed. |
| 16:36:52–16:37:41 | `policies` · same check with five additional branches | 1 | 95 tests passed with no skips. Kover covered 238/238 lines. Detekt reported 22 findings. |
| 20:32:37–20:33:28 | `combined` · `./gradlew dependencyCheckAnalyze` | 1 | 241 dependencies scanned. Eight blocking CVE IDs. |
| 20:33:09–20:33:42 | `verified` · `./gradlew check --rerun-tasks` | 0 | Repeat passed with six tasks executed and matching Detekt XML. |
| 20:33:56–20:34:01 | `combined` · `./gradlew --offline dependencies --configuration` for `detekt` and `productionRuntimeClasspath` | 0 | The two flagged Kotlin analysis components appear only in the Detekt graph of these two configurations. |

## Reproduction

In a disposable copy of `a46e85d`, add only the pinned plugin. Create one test class per package using valid class names. Start with `com.example.normal`, the application root plus each of `.ok2Name`, `.bad_name` and `.Upper`, and the lookalikes `br.com.other.ai_workflow_monitor` and `br.com.rhribeiro.ai_workflow_monitor_other`. Run the RED command. Repeat with the candidate configuration and add `class badClassName` in the ordinary package. Confirm that only the four invalid packages and the class fail. Run the positive check on a fresh copy without fixtures.

For the combined foundation, use `b82c0e6` from AWM-011, apply the build and verification changes from `git diff 32d1561 2b58479 -- build.gradle.kts gradle/verification`, then the AWM-013 changes from `git diff -U1 a46e85d 1035f15 -- build.gradle.kts config`. Run `./gradlew --init-script gradle/verification/dependency-check.init.gradle assemble test check --continue`. The init script checks the scanner threshold offline. The live scan is a separate command.

Detekt produced XML, HTML, Markdown and SARIF in `build/reports/detekt/`. Clean XML SHA-256 was `f491e274f0d208f81c3edbc7c1097c30db590a3822fcf579468ac814d9ccc62b` on both positive builds. The probe XML contained exactly five errors. Test XML is in `build/test-results/test/` and coverage reports are under `build/reports/kover/`.

## Policy branch handoff

For this separate compatibility run, apply each listed revision's `src` changes relative to `95e6d48` to the combined foundation. The findings below belong to those inputs. No policy branch was edited or merged.

| Owner and revision | Findings | File and line |
|---|---:|---|
| [AWM-001](../../../kanban/tasks/AWM-001.md) · `915bb54` | 1 | `ProjectAccessPolicy.kt` return count at 38 |
| [AWM-002](../../../kanban/tasks/AWM-002.md) · `cc73a76` | 1 | `RetentionPolicy.kt` return count at 25 |
| [AWM-003](../../../kanban/tasks/AWM-003.md) · `8cd7911` | 8 | `WorkloadChecks.kt` complexity and length at 36, loop jumps at 55 and 63, return count at 117. `ReferenceWorkloadTest.kt` long lines at 142, 208 and 209. |
| [AWM-005](../../../kanban/tasks/AWM-005.md) · `bfdde83` | 3 | `HistoryQueryPolicy.kt` complexity and return count at 65, loop jumps at 117 |
| [AWM-006](../../../kanban/tasks/AWM-006.md) · `f5be24b` | 9 | `ReconnectRecoveryPolicy.kt` complexity and return count at 71 and 105, complex condition at 81, nesting at 105 and loop jumps at 125. `ReconnectRecoveryPolicyTest.kt` long lines at 105 and 215. |

## Security and acceptance

Dependency-Check 13.1.0 produced JSON and HTML under `combined/build/reports/dependency-check/`. The report contains 17 matches across 11 distinct CVE IDs. The inclusive 7.0 policy blocked eight IDs. Three match [AWM-014's prior report](../../AWM-014/scan-20261229T161723Z/gate-result.md). The scanner attributed five additional blocking IDs to bundled components on the Detekt classpath.

| Reported component | Additional blocking IDs |
|---|---|
| Protobuf bundled in Kotlin analysis API 2.5.0 | CVE-2024-7254, CVE-2022-3171 |
| JetBrains Log4j fork bundled in Kotlin analysis API IntelliJ components 2.5.0 | CVE-2020-9493, CVE-2022-23307, CVE-2023-26464 |

These scanner matches require applicability review. The .NET analyzer lacked its runtime and OSS Index lacked credentials. Separate secret-scan evidence is missing. No suppressions, credentials or gate exceptions were introduced. Engineering must resolve the security findings and provide that evidence before independent reviews and Product Owner acceptance. Domain, integration, OpenAPI and migration checks do not apply to the Gradle and Detekt configuration change.

The manager released the idle checkout after validation. The branch remains at `1035f15` and GATE-013 remains open. Local build artifacts are preserved under `.kotlin/retained-AWM-013-1035f15/.kotlin/` in the main checkout.
